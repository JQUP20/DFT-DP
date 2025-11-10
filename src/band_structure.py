#!/usr/bin/env python3
"""
能带结构计算模块

此模块用于计算单层石墨烯沿高对称k点路径的能带结构。
石墨烯的布里渊区高对称点: Γ-M-K-Γ
"""

import numpy as np
from ase.io import read


def get_graphene_kpath(cell, npoints=100):
    """
    获取石墨烯的高对称k点路径

    石墨烯六角晶格的高对称点:
    - Γ (Gamma): (0, 0, 0) - 布里渊区中心
    - M: (1/2, 0, 0) - 六边形边的中点
    - K: (1/3, 1/3, 0) - 六边形顶点

    参数:
        cell: 晶胞
        npoints (int): 每段路径的k点数

    返回:
        kpath: k点路径
        special_points: 高对称点字典
        labels: 路径标签
    """
    from ase.dft.kpoints import bandpath

    # 定义高对称点 (分数坐标)
    special_points = {
        'G': [0.0, 0.0, 0.0],    # Gamma点
        'M': [0.5, 0.0, 0.0],    # M点
        'K': [1./3., 1./3., 0.0] # K点
    }

    # 定义路径: Γ-M-K-Γ
    path = 'GMK'  # 这将创建 Γ-M-K 路径

    # 使用ASE的bandpath功能
    from ase import Atoms
    dummy_atoms = Atoms('C', cell=cell, pbc=[True, True, False])
    kpath = bandpath(path, dummy_atoms.cell, npoints=npoints,
                     special_points=special_points)

    return kpath, special_points


def calculate_band_structure_gpaw(atoms=None, gpw_file=None,
                                   output_dir='../results', npoints=100):
    """
    使用GPAW计算能带结构

    参数:
        atoms (ase.Atoms): 原子结构
        gpw_file (str): 自洽计算的GPAW文件
        output_dir (str): 输出目录
        npoints (int): 每段路径的k点数

    返回:
        bs: 能带结构对象
    """
    try:
        from gpaw import GPAW
    except ImportError:
        print("错误: 未安装GPAW")
        return None

    # 加载自洽计算结果
    if gpw_file is None:
        gpw_file = f'{output_dir}/graphene_gs.gpw'

    print("\n" + "="*60)
    print("计算能带结构")
    print("="*60)
    print(f"从文件加载: {gpw_file}")

    calc = GPAW(gpw_file, txt=None)

    if atoms is None:
        atoms = calc.get_atoms()

    # 获取k点路径
    kpath, special_points = get_graphene_kpath(atoms.cell, npoints)

    print(f"k点路径: Γ-M-K-Γ")
    print(f"每段点数: {npoints}")
    print(f"高对称点:")
    for label, coords in special_points.items():
        print(f"  {label}: {coords}")

    # 计算能带结构
    print("\n正在计算能带...")
    bs = calc.band_structure()
    bs_path = calc.get_band_structure(kpath)

    # 保存能带数据
    bs_file = f'{output_dir}/band_structure.json'
    bs_path.write(bs_file)
    print(f"✓ 能带结构已保存至: {bs_file}")
    print("="*60 + "\n")

    return bs_path


def create_vasp_band_inputs(atoms, output_dir='../vasp_bands'):
    """
    创建VASP能带计算输入文件

    参数:
        atoms (ase.Atoms): 原子结构
        output_dir (str): 输出目录
    """
    import os
    from ase.io import write

    os.makedirs(output_dir, exist_ok=True)

    # 保存POSCAR
    write(f'{output_dir}/POSCAR', atoms, format='vasp')

    # 创建能带计算的INCAR
    incar_content = """# VASP能带计算输入参数 - 石墨烯

# 基本设置
SYSTEM = Graphene Band Structure
PREC = Accurate
ENCUT = 500
EDIFF = 1E-6
ISMEAR = 0
SIGMA = 0.05
NELM = 100

# 非自洽计算
ISTART = 1
ICHARG = 11
LWAVE = .FALSE.
LCHARG = .FALSE.

# 能带计算
LORBIT = 11
NEDOS = 2000

# 并行化
NCORE = 4

# 其他设置
LREAL = .FALSE.
ALGO = Normal
"""

    with open(f'{output_dir}/INCAR', 'w') as f:
        f.write(incar_content)

    # 创建能带KPOINTS (沿高对称路径)
    kpoints_content = """K-Path for Band Structure
40          ! 每段的k点数
Line-mode   ! 线模式
Reciprocal  ! 倒空间坐标

0.0000 0.0000 0.0000  ! Gamma
0.5000 0.0000 0.0000  ! M

0.5000 0.0000 0.0000  ! M
0.3333 0.3333 0.0000  ! K

0.3333 0.3333 0.0000  ! K
0.0000 0.0000 0.0000  ! Gamma
"""

    with open(f'{output_dir}/KPOINTS', 'w') as f:
        f.write(kpoints_content)

    # 创建说明文件
    readme_content = """# VASP能带结构计算

## 计算步骤:

1. 首先运行自洽计算（使用../vasp_inputs/中的输入文件）

2. 将CHGCAR文件复制到此目录:
   ```bash
   cp ../vasp_scf/CHGCAR .
   ```

3. 运行能带计算:
   ```bash
   vasp_std
   ```

4. 使用提供的可视化脚本绘制能带图

## 高对称点:

- Γ (Gamma): (0.0, 0.0, 0.0) - 布里渊区中心
- M: (0.5, 0.0, 0.0) - 布里渊区边界中点
- K: (1/3, 1/3, 0.0) - 布里渊区顶点

石墨烯的狄拉克点位于K点附近。
"""

    with open(f'{output_dir}/README.md', 'w') as f:
        f.write(readme_content)

    print(f"\n✓ VASP能带计算输入文件已创建在: {output_dir}/")
    print("  - POSCAR (结构文件)")
    print("  - INCAR (能带计算参数)")
    print("  - KPOINTS (高对称k点路径)")
    print("  - README.md (使用说明)")
    print("\n  请查看README.md了解计算步骤\n")


def extract_vasp_bands(vasprun_xml='vasprun.xml', output_dir='../results'):
    """
    从VASP输出提取能带数据

    参数:
        vasprun_xml (str): vasprun.xml文件路径
        output_dir (str): 输出目录

    返回:
        kpoints, eigenvalues, efermi
    """
    try:
        from pymatgen.io.vasp import Vasprun
    except ImportError:
        print("错误: 未安装pymatgen。请使用 'pip install pymatgen' 安装。")
        return None, None, None

    print(f"\n从VASP输出提取能带数据: {vasprun_xml}")

    # 读取vasprun.xml
    vasprun = Vasprun(vasprun_xml)

    # 获取能带结构
    bs = vasprun.get_band_structure(line_mode=True)

    # 提取数据
    efermi = bs.efermi
    kpoints = [k for k in range(len(bs.kpoints))]

    # 获取本征值 (相对于费米能级)
    eigenvalues = []
    for band_idx in range(bs.nb_bands):
        band_energies = [bs.bands[0][band_idx][k] - efermi
                        for k in range(len(bs.kpoints))]
        eigenvalues.append(band_energies)

    eigenvalues = np.array(eigenvalues).T

    # 保存数据
    output_file = f'{output_dir}/vasp_bands.dat'
    header = 'k-point index    ' + '    '.join([f'Band_{i+1}'
                                                  for i in range(bs.nb_bands)])

    np.savetxt(output_file, np.column_stack([kpoints, eigenvalues]),
               header=header)

    print(f"✓ 能带数据已保存至: {output_file}")
    print(f"  费米能级: {efermi:.4f} eV")
    print(f"  能带数: {bs.nb_bands}")
    print(f"  k点数: {len(bs.kpoints)}\n")

    return kpoints, eigenvalues, efermi


if __name__ == "__main__":
    import os

    # 创建输出目录
    os.makedirs('../results', exist_ok=True)

    # 读取石墨烯结构
    print("读取石墨烯结构...")
    try:
        atoms = read('../structures/graphene_unitcell.vasp')
        print(f"✓ 已读取 {len(atoms)} 个原子\n")
    except FileNotFoundError:
        print("错误: 未找到结构文件。请先运行 graphene_structure.py")
        exit(1)

    # 生成VASP能带计算输入文件
    create_vasp_band_inputs(atoms)

    # 如果安装了GPAW且已完成自洽计算，可以取消下面的注释
    # bs = calculate_band_structure_gpaw(atoms)

    print("\n提示: 要使用GPAW计算能带，请先运行dft_calculation.py完成自洽计算")
