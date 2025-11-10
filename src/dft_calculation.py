#!/usr/bin/env python3
"""
DFT电子结构计算模块

此模块用于执行单层石墨烯的DFT计算，包括自洽计算和
电子态密度分析。

支持的DFT代码:
- GPAW (开源，基于Python)
- VASP (商业软件，通过ASE接口)
"""

import numpy as np
from ase.io import read, write


def run_gpaw_scf(atoms, output_dir='../results', mode='PW',
                 ecut=500, kpts=(12, 12, 1), xc='PBE',
                 smearing=0.1, convergence={'energy': 0.0001}):
    """
    使用GPAW执行自洽DFT计算

    参数:
        atoms (ase.Atoms): 输入原子结构
        output_dir (str): 输出目录
        mode (str): 计算模式 ('PW' 为平面波基组, 'fd' 为实空间有限差分)
        ecut (float): 平面波截断能量 (eV)
        kpts (tuple): k点网格
        xc (str): 交换关联泛函 ('PBE', 'LDA', 'GLLBSC' 等)
        smearing (float): Fermi-Dirac展宽 (eV)
        convergence (dict): 收敛标准

    返回:
        calc: GPAW计算器对象
    """
    try:
        from gpaw import GPAW, PW, FermiDirac
    except ImportError:
        print("错误: 未安装GPAW。请使用 'pip install gpaw' 安装。")
        print("或参考: https://wiki.fysik.dtu.dk/gpaw/install.html")
        return None

    # 设置GPAW计算器
    if mode == 'PW':
        calc = GPAW(
            mode=PW(ecut),                    # 平面波模式，截断能量
            xc=xc,                            # 交换关联泛函
            kpts=kpts,                        # k点采样
            occupations=FermiDirac(smearing), # Fermi-Dirac分布
            convergence=convergence,          # 收敛标准
            txt=f'{output_dir}/gpaw_scf.txt'  # 输出文件
        )
    else:
        calc = GPAW(
            mode='fd',                        # 实空间模式
            h=0.18,                           # 网格间距 (Å)
            xc=xc,
            kpts=kpts,
            occupations=FermiDirac(smearing),
            convergence=convergence,
            txt=f'{output_dir}/gpaw_scf.txt'
        )

    # 将计算器附加到原子对象
    atoms.calc = calc

    print("\n" + "="*60)
    print("开始GPAW自洽计算")
    print("="*60)
    print(f"交换关联泛函: {xc}")
    print(f"k点网格: {kpts}")
    print(f"截断能量: {ecut} eV" if mode == 'PW' else f"网格间距: 0.18 Å")
    print(f"展宽: {smearing} eV")
    print("="*60 + "\n")

    # 执行自洽计算
    energy = atoms.get_potential_energy()
    forces = atoms.get_forces()

    print(f"\n✓ 自洽计算完成！")
    print(f"总能量: {energy:.6f} eV")
    print(f"最大受力: {np.max(np.abs(forces)):.6f} eV/Å\n")

    # 保存计算器
    calc.write(f'{output_dir}/graphene_gs.gpw')
    print(f"计算器已保存至: {output_dir}/graphene_gs.gpw\n")

    return calc


def calculate_dos(calc=None, gpw_file=None, output_dir='../results',
                  width=0.1, npts=1001):
    """
    计算电子态密度 (DOS)

    参数:
        calc: GPAW计算器对象
        gpw_file (str): 保存的GPAW文件路径
        output_dir (str): 输出目录
        width (float): 高斯展宽 (eV)
        npts (int): 能量点数

    返回:
        energies, dos: 能量和DOS数组
    """
    try:
        from gpaw import GPAW
    except ImportError:
        print("错误: 未安装GPAW")
        return None, None

    # 加载计算器
    if calc is None:
        if gpw_file is None:
            gpw_file = f'{output_dir}/graphene_gs.gpw'
        print(f"从文件加载: {gpw_file}")
        calc = GPAW(gpw_file, txt=None)

    # 计算DOS
    print("\n计算电子态密度...")
    energies, dos = calc.get_dos(width=width, npts=npts)

    # 保存DOS数据
    dos_file = f'{output_dir}/dos.dat'
    np.savetxt(dos_file, np.column_stack([energies, dos]),
               header='Energy (eV)    DOS (states/eV)')
    print(f"DOS数据已保存至: {dos_file}\n")

    return energies, dos


def analyze_bandgap(calc=None, gpw_file=None, output_dir='../results'):
    """
    分析带隙

    参数:
        calc: GPAW计算器对象
        gpw_file (str): 保存的GPAW文件路径
        output_dir (str): 输出目录

    返回:
        bandgap (float): 带隙值 (eV)
    """
    try:
        from gpaw import GPAW
    except ImportError:
        print("错误: 未安装GPAW")
        return None

    # 加载计算器
    if calc is None:
        if gpw_file is None:
            gpw_file = f'{output_dir}/graphene_gs.gpw'
        calc = GPAW(gpw_file, txt=None)

    # 获取本征值
    try:
        # 获取费米能级
        efermi = calc.get_fermi_level()

        # 获取能带
        nbands = calc.get_number_of_bands()
        nkpts = len(calc.get_ibz_k_points())

        print("\n" + "="*60)
        print("能带结构分析")
        print("="*60)
        print(f"费米能级: {efermi:.4f} eV")
        print(f"能带数: {nbands}")
        print(f"k点数: {nkpts}")

        # 获取所有k点的本征值
        eigenvalues = np.array([calc.get_eigenvalues(kpt=k, spin=0)
                                for k in range(nkpts)])

        # 找到价带顶和导带底
        vbm = np.max(eigenvalues[eigenvalues <= efermi])  # 价带最大值
        cbm = np.min(eigenvalues[eigenvalues > efermi])   # 导带最小值

        # 计算带隙
        bandgap = cbm - vbm

        print(f"价带顶 (VBM): {vbm:.4f} eV")
        print(f"导带底 (CBM): {cbm:.4f} eV")
        print(f"带隙: {bandgap:.4f} eV")

        if bandgap < 0.01:
            print("材料类型: 零带隙半导体/半金属")
        elif bandgap < 0.1:
            print("材料类型: 小带隙半导体")
        else:
            print("材料类型: 半导体")

        print("="*60 + "\n")

        return bandgap

    except Exception as e:
        print(f"带隙分析出错: {str(e)}")
        return None


def create_vasp_inputs(atoms, output_dir='../vasp_inputs'):
    """
    创建VASP输入文件

    参数:
        atoms (ase.Atoms): 原子结构
        output_dir (str): 输出目录
    """
    import os
    os.makedirs(output_dir, exist_ok=True)

    # 保存POSCAR
    write(f'{output_dir}/POSCAR', atoms, format='vasp')

    # 创建INCAR
    incar_content = """# VASP输入参数 - 石墨烯DFT计算

# 基本设置
SYSTEM = Graphene Monolayer
PREC = Accurate
ENCUT = 500
EDIFF = 1E-6
ISMEAR = 0
SIGMA = 0.1
NELM = 100

# 电子结构计算
ISTART = 0
ICHARG = 2
LWAVE = .TRUE.
LCHARG = .TRUE.

# 并行化
NCORE = 4

# 其他设置
LORBIT = 11
LREAL = Auto
ALGO = Normal
"""

    with open(f'{output_dir}/INCAR', 'w') as f:
        f.write(incar_content)

    # 创建KPOINTS
    kpoints_content = """K-Points
0
Gamma
12 12 1
0 0 0
"""

    with open(f'{output_dir}/KPOINTS', 'w') as f:
        f.write(kpoints_content)

    print(f"\n✓ VASP输入文件已创建在: {output_dir}/")
    print("  - POSCAR (结构文件)")
    print("  - INCAR (计算参数)")
    print("  - KPOINTS (k点设置)")
    print("  注意: 还需要POTCAR赝势文件\n")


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

    # 选择计算方法
    print("="*60)
    print("DFT计算选项:")
    print("  1. GPAW (需要安装GPAW)")
    print("  2. 生成VASP输入文件")
    print("="*60)

    # 这里默认生成VASP输入文件
    create_vasp_inputs(atoms)

    # 如果安装了GPAW，可以取消下面的注释运行计算
    # calc = run_gpaw_scf(atoms, kpts=(12, 12, 1), ecut=500)
    # if calc is not None:
    #     analyze_bandgap(calc)
    #     calculate_dos(calc)
