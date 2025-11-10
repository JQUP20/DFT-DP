#!/usr/bin/env python3
"""
测试石墨烯结构生成功能
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src'))

import numpy as np
from graphene_structure import create_graphene_structure, create_supercell


def test_unit_cell():
    """测试原胞生成"""
    print("测试原胞生成...")

    atoms = create_graphene_structure(a=2.46, vacuum=15.0)

    # 检查原子数
    assert len(atoms) == 2, "原胞应包含2个原子"

    # 检查元素
    symbols = atoms.get_chemical_symbols()
    assert all(s == 'C' for s in symbols), "所有原子应为碳"

    # 检查晶胞参数
    cell = atoms.get_cell()
    a_length = np.linalg.norm(cell[0])
    assert abs(a_length - 2.46) < 0.01, "晶格常数a应约为2.46 Å"

    # 检查真空层
    c_length = np.linalg.norm(cell[2])
    assert abs(c_length - 15.0) < 0.01, "真空层应为15.0 Å"

    print("✓ 原胞生成测试通过")


def test_supercell():
    """测试超胞生成"""
    print("测试超胞生成...")

    atoms = create_graphene_structure(a=2.46, vacuum=15.0)
    supercell = create_supercell(atoms, nx=2, ny=2)

    # 检查原子数
    assert len(supercell) == 8, "2×2超胞应包含8个原子"

    # 检查晶胞参数
    cell = supercell.get_cell()
    a_length = np.linalg.norm(cell[0])
    assert abs(a_length - 2.46*2) < 0.01, "超胞晶格常数应为2×a"

    print("✓ 超胞生成测试通过")


def test_bond_length():
    """测试C-C键长"""
    print("测试C-C键长...")

    atoms = create_graphene_structure(a=2.46, vacuum=15.0)

    # 计算两个碳原子之间的距离
    pos = atoms.get_positions()
    dist = np.linalg.norm(pos[0] - pos[1])

    # 石墨烯的C-C键长约为1.42 Å
    expected_bond_length = 1.42
    assert abs(dist - expected_bond_length) < 0.05, \
        f"C-C键长应约为{expected_bond_length} Å，实际为{dist:.3f} Å"

    print(f"✓ C-C键长测试通过: {dist:.3f} Å")


def test_symmetry():
    """测试对称性"""
    print("测试对称性...")

    atoms = create_graphene_structure(a=2.46, vacuum=15.0)
    pos = atoms.get_positions()

    # 检查原子是否在同一平面（z坐标相同）
    z_coords = pos[:, 2]
    assert np.allclose(z_coords, z_coords[0]), "所有原子应在同一平面"

    print("✓ 对称性测试通过")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("石墨烯结构生成测试")
    print("="*60 + "\n")

    try:
        test_unit_cell()
        test_supercell()
        test_bond_length()
        test_symmetry()

        print("\n" + "="*60)
        print("所有测试通过！")
        print("="*60 + "\n")

    except AssertionError as e:
        print(f"\n✗ 测试失败: {e}\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ 错误: {e}\n")
        sys.exit(1)
