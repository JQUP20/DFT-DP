#!/usr/bin/env python3
"""
完整的石墨烯DFT计算工作流程示例

这个脚本演示了从结构生成到结果可视化的完整流程。
"""

import os
import sys

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src'))

import numpy as np
from graphene_structure import (create_graphene_structure,
                                print_structure_info,
                                save_structure)
from dft_calculation import create_vasp_inputs
from band_structure import create_vasp_band_inputs
from visualize import plot_brillouin_zone


def main():
    """
    主工作流程
    """
    print("\n" + "="*70)
    print("石墨烯DFT计算完整工作流程")
    print("="*70)

    # 创建必要的目录
    os.makedirs('../structures', exist_ok=True)
    os.makedirs('../results', exist_ok=True)
    os.makedirs('../docs', exist_ok=True)

    # =========================================================================
    # 步骤1: 生成晶体结构
    # =========================================================================
    print("\n" + "-"*70)
    print("步骤 1/5: 生成石墨烯晶体结构")
    print("-"*70)

    # 创建石墨烯原胞
    graphene = create_graphene_structure(a=2.46, vacuum=15.0)

    # 打印结构信息
    print_structure_info(graphene)

    # 保存为不同格式
    save_structure(graphene, '../structures/graphene.vasp', format='vasp')
    save_structure(graphene, '../structures/graphene.cif', format='cif')
    save_structure(graphene, '../structures/graphene.xyz', format='xyz')

    print("✓ 结构文件已生成")

    # =========================================================================
    # 步骤2: 创建VASP输入文件
    # =========================================================================
    print("\n" + "-"*70)
    print("步骤 2/5: 创建VASP自洽计算输入文件")
    print("-"*70)

    create_vasp_inputs(graphene, output_dir='../vasp_scf')
    print("✓ VASP自洽计算输入文件已创建")

    # =========================================================================
    # 步骤3: 创建能带计算输入文件
    # =========================================================================
    print("\n" + "-"*70)
    print("步骤 3/5: 创建VASP能带计算输入文件")
    print("-"*70)

    create_vasp_band_inputs(graphene, output_dir='../vasp_bands')
    print("✓ VASP能带计算输入文件已创建")

    # =========================================================================
    # 步骤4: 可视化
    # =========================================================================
    print("\n" + "-"*70)
    print("步骤 4/5: 生成可视化图形")
    print("-"*70)

    # 绘制布里渊区
    plot_brillouin_zone()
    print("✓ 布里渊区图已生成")

    # =========================================================================
    # 步骤5: 输出使用说明
    # =========================================================================
    print("\n" + "-"*70)
    print("步骤 5/5: 下一步操作说明")
    print("-"*70)

    print("""
接下来的步骤:

1. 运行VASP自洽计算:
   cd vasp_scf
   vasp_std  # 或使用您的VASP执行命令

2. 检查自洽计算收敛:
   grep "free energy" OUTCAR

3. 运行能带计算:
   cd ../vasp_bands
   cp ../vasp_scf/CHGCAR .  # 复制电荷密度
   vasp_std

4. 提取和可视化结果:
   cd ../src
   python visualize.py

或者，如果您安装了GPAW:

1. 运行自洽计算:
   cd src
   python -c "
   from ase.io import read
   from dft_calculation import run_gpaw_scf, analyze_bandgap, calculate_dos

   atoms = read('../structures/graphene.vasp')
   calc = run_gpaw_scf(atoms, kpts=(12,12,1), ecut=500)
   analyze_bandgap(calc)
   calculate_dos(calc)
   "

2. 运行能带计算:
   python -c "
   from ase.io import read
   from band_structure import calculate_band_structure_gpaw

   atoms = read('../structures/graphene.vasp')
   calculate_band_structure_gpaw(atoms)
   "

3. 可视化:
   python visualize.py

更多信息请查看 README.md 和 docs/theory.md
""")

    print("="*70)
    print("工作流程完成！")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
