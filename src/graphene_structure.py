#!/usr/bin/env python3
"""
石墨烯晶体结构生成模块

此模块用于生成单层石墨烯的晶体结构，可输出多种格式
用于后续的DFT计算。
"""

import numpy as np
from ase import Atoms
from ase.io import write


def create_graphene_structure(a=2.46, vacuum=15.0):
    """
    创建单层石墨烯的原子结构

    参数:
        a (float): 石墨烯的晶格常数 (Å)，默认为2.46 Å
        vacuum (float): z方向的真空层厚度 (Å)，默认为15.0 Å

    返回:
        atoms (ase.Atoms): 石墨烯的原子结构对象
    """

    # 石墨烯的晶格矢量
    # a1 = a * (1, 0, 0)
    # a2 = a * (1/2, sqrt(3)/2, 0)
    cell = [
        [a, 0, 0],
        [a/2, a*np.sqrt(3)/2, 0],
        [0, 0, vacuum]
    ]

    # 原胞中的两个碳原子位置
    # 位置以分数坐标表示
    positions = [
        [0.0, 0.0, 0.5],           # 第一个碳原子
        [1.0/3.0, 2.0/3.0, 0.5]    # 第二个碳原子
    ]

    # 创建石墨烯结构
    atoms = Atoms(
        symbols='C2',
        scaled_positions=positions,
        cell=cell,
        pbc=[True, True, False]  # xy方向周期性，z方向非周期性
    )

    return atoms


def create_supercell(atoms, nx=1, ny=1):
    """
    创建石墨烯的超胞结构

    参数:
        atoms (ase.Atoms): 原始原子结构
        nx (int): x方向的重复次数
        ny (int): y方向的重复次数

    返回:
        supercell (ase.Atoms): 超胞结构
    """
    supercell = atoms.repeat((nx, ny, 1))
    return supercell


def save_structure(atoms, filename, format='vasp'):
    """
    保存结构文件

    参数:
        atoms (ase.Atoms): 原子结构
        filename (str): 输出文件名
        format (str): 文件格式 ('vasp', 'cif', 'xyz', 'json' 等)
    """
    write(filename, atoms, format=format)
    print(f"结构文件已保存至: {filename}")


def print_structure_info(atoms):
    """
    打印结构信息

    参数:
        atoms (ase.Atoms): 原子结构
    """
    print("\n" + "="*60)
    print("石墨烯结构信息")
    print("="*60)
    print(f"原子数量: {len(atoms)}")
    print(f"化学式: {atoms.get_chemical_formula()}")
    print(f"\n晶格矢量 (Å):")
    for i, vec in enumerate(atoms.get_cell()):
        print(f"  a{i+1} = [{vec[0]:8.4f}, {vec[1]:8.4f}, {vec[2]:8.4f}]")

    print(f"\n晶格常数:")
    cell_lengths = atoms.get_cell_lengths_and_angles()
    print(f"  a = {cell_lengths[0]:.4f} Å")
    print(f"  b = {cell_lengths[1]:.4f} Å")
    print(f"  c = {cell_lengths[2]:.4f} Å")
    print(f"  α = {cell_lengths[3]:.2f}°")
    print(f"  β = {cell_lengths[4]:.2f}°")
    print(f"  γ = {cell_lengths[5]:.2f}°")

    print(f"\n原子位置 (笛卡尔坐标, Å):")
    for i, (symbol, pos) in enumerate(zip(atoms.get_chemical_symbols(),
                                           atoms.get_positions())):
        print(f"  {i+1}. {symbol:2s} [{pos[0]:8.4f}, {pos[1]:8.4f}, {pos[2]:8.4f}]")

    print("="*60 + "\n")


if __name__ == "__main__":
    # 创建石墨烯原胞
    print("创建单层石墨烯原胞结构...")
    graphene = create_graphene_structure(a=2.46, vacuum=15.0)

    # 打印结构信息
    print_structure_info(graphene)

    # 保存结构文件（多种格式）
    save_structure(graphene, "../structures/graphene_unitcell.vasp", format='vasp')
    save_structure(graphene, "../structures/graphene_unitcell.cif", format='cif')
    save_structure(graphene, "../structures/graphene_unitcell.xyz", format='xyz')

    # 创建2x2超胞（可选）
    print("\n创建2x2超胞结构...")
    supercell = create_supercell(graphene, nx=2, ny=2)
    print_structure_info(supercell)
    save_structure(supercell, "../structures/graphene_2x2.vasp", format='vasp')

    print("\n✓ 石墨烯结构文件创建完成！")
