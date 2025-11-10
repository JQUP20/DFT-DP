#!/usr/bin/env python3
"""
可视化模块

此模块提供各种可视化功能:
- 晶体结构可视化
- 能带结构图
- 电子态密度图
- 布里渊区图示
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib import rcParams

# 设置中文字体和绘图风格
rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans']
rcParams['font.size'] = 12
rcParams['axes.linewidth'] = 1.5
rcParams['lines.linewidth'] = 2


def plot_structure(atoms, filename='structure.png', show_cell=True,
                   rotation='10x,10y,0z'):
    """
    可视化晶体结构

    参数:
        atoms (ase.Atoms): 原子结构
        filename (str): 输出文件名
        show_cell (bool): 是否显示晶胞边界
        rotation (str): 视角旋转
    """
    try:
        from ase.visualize import view
        from ase.io import write
    except ImportError:
        print("错误: 需要ASE库")
        return

    print(f"\n保存结构图至: {filename}")

    # 保存为PNG图像
    write(filename, atoms, format='png', rotation=rotation,
          show_unit_cell=2 if show_cell else 0)

    print("✓ 结构可视化完成\n")


def plot_dos(energies=None, dos=None, dos_file=None,
             output_file='dos.png', efermi=0.0, xlim=(-10, 10)):
    """
    绘制态密度图

    参数:
        energies (array): 能量数组
        dos (array): DOS数组
        dos_file (str): DOS数据文件路径
        output_file (str): 输出图像文件名
        efermi (float): 费米能级 (eV)
        xlim (tuple): x轴范围
    """
    # 读取DOS数据
    if energies is None or dos is None:
        if dos_file is None:
            dos_file = '../results/dos.dat'
        try:
            data = np.loadtxt(dos_file)
            energies = data[:, 0] - efermi  # 相对于费米能级
            dos = data[:, 1]
        except FileNotFoundError:
            print(f"错误: 未找到DOS文件 {dos_file}")
            return

    # 创建图形
    fig, ax = plt.subplots(figsize=(8, 6))

    # 绘制DOS
    ax.plot(energies, dos, 'b-', linewidth=2, label='DOS')

    # 添加费米能级线
    ax.axvline(0, color='red', linestyle='--', linewidth=1.5,
               label='Fermi Level')

    # 在费米能级处填充
    ax.fill_between(energies, 0, dos, where=(energies <= 0),
                    alpha=0.3, color='blue', label='Occupied')

    # 设置标签和标题
    ax.set_xlabel('Energy - E$_F$ (eV)', fontsize=14)
    ax.set_ylabel('Density of States (states/eV)', fontsize=14)
    ax.set_title('Electronic Density of States - Graphene', fontsize=16, fontweight='bold')

    # 设置范围
    ax.set_xlim(xlim)
    ax.set_ylim(bottom=0)

    # 添加网格
    ax.grid(True, alpha=0.3, linestyle='--')

    # 图例
    ax.legend(frameon=True, loc='best')

    # 调整布局并保存
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"\n✓ DOS图已保存至: {output_file}\n")

    plt.close()


def plot_band_structure(kpoints=None, eigenvalues=None, band_file=None,
                       output_file='bands.png', efermi=0.0,
                       ylim=(-10, 10), special_points=None):
    """
    绘制能带结构图

    参数:
        kpoints (array): k点数组
        eigenvalues (array): 本征值数组 [nkpts, nbands]
        band_file (str): 能带数据文件路径
        output_file (str): 输出图像文件名
        efermi (float): 费米能级 (eV)
        ylim (tuple): y轴范围 (能量范围)
        special_points (dict): 高对称点位置和标签
    """
    # 读取能带数据
    if kpoints is None or eigenvalues is None:
        if band_file is None:
            band_file = '../results/vasp_bands.dat'
        try:
            data = np.loadtxt(band_file)
            kpoints = data[:, 0]
            eigenvalues = data[:, 1:]
        except FileNotFoundError:
            print(f"错误: 未找到能带文件 {band_file}")
            return

    # 创建图形
    fig, ax = plt.subplots(figsize=(8, 10))

    # 绘制能带
    nbands = eigenvalues.shape[1]
    for i in range(nbands):
        ax.plot(kpoints, eigenvalues[:, i] - efermi, 'b-', linewidth=1.5, alpha=0.8)

    # 添加费米能级线
    ax.axhline(0, color='red', linestyle='--', linewidth=2,
               label='Fermi Level', zorder=100)

    # 添加高对称点的分隔线
    if special_points is None:
        # 石墨烯默认高对称点
        npoints = len(kpoints)
        special_points = {
            'Γ': 0,
            'M': npoints // 3,
            'K': 2 * npoints // 3,
            'Γ': npoints - 1
        }

    # 绘制高对称点分隔线
    for label, pos in special_points.items():
        if isinstance(pos, int):
            ax.axvline(pos, color='gray', linestyle='-', linewidth=1, alpha=0.5)

    # 设置x轴标签（高对称点）
    if special_points:
        positions = list(special_points.values())
        labels = list(special_points.keys())
        ax.set_xticks(positions)
        ax.set_xticklabels(labels, fontsize=14)

    # 设置标签和标题
    ax.set_ylabel('Energy - E$_F$ (eV)', fontsize=14)
    ax.set_title('Electronic Band Structure - Graphene', fontsize=16, fontweight='bold')

    # 设置范围
    ax.set_xlim(kpoints[0], kpoints[-1])
    ax.set_ylim(ylim)

    # 添加网格
    ax.grid(True, alpha=0.3, linestyle='--', axis='y')

    # 图例
    ax.legend(frameon=True, loc='best')

    # 调整布局并保存
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"\n✓ 能带图已保存至: {output_file}\n")

    plt.close()


def plot_band_and_dos(band_file=None, dos_file=None,
                      output_file='band_dos.png',
                      efermi=0.0, ylim=(-10, 10)):
    """
    绘制能带结构和DOS的组合图

    参数:
        band_file (str): 能带数据文件
        dos_file (str): DOS数据文件
        output_file (str): 输出文件名
        efermi (float): 费米能级
        ylim (tuple): 能量范围
    """
    # 读取数据
    try:
        # 读取能带
        if band_file is None:
            band_file = '../results/vasp_bands.dat'
        band_data = np.loadtxt(band_file)
        kpoints = band_data[:, 0]
        eigenvalues = band_data[:, 1:] - efermi

        # 读取DOS
        if dos_file is None:
            dos_file = '../results/dos.dat'
        dos_data = np.loadtxt(dos_file)
        energies = dos_data[:, 0] - efermi
        dos = dos_data[:, 1]

    except FileNotFoundError as e:
        print(f"错误: {e}")
        return

    # 创建图形，两个子图
    fig = plt.figure(figsize=(14, 8))
    gs = fig.add_gridspec(1, 2, width_ratios=[3, 1], wspace=0.05)
    ax1 = fig.add_subplot(gs[0])  # 能带图
    ax2 = fig.add_subplot(gs[1], sharey=ax1)  # DOS图

    # 绘制能带结构
    nbands = eigenvalues.shape[1]
    for i in range(nbands):
        ax1.plot(kpoints, eigenvalues[:, i], 'b-', linewidth=1.5, alpha=0.8)

    ax1.axhline(0, color='red', linestyle='--', linewidth=2, label='Fermi Level')

    # 设置能带图属性
    ax1.set_ylabel('Energy - E$_F$ (eV)', fontsize=14)
    ax1.set_title('Band Structure', fontsize=14, fontweight='bold')
    ax1.set_ylim(ylim)
    ax1.grid(True, alpha=0.3, linestyle='--', axis='y')

    # 设置高对称点标签
    npoints = len(kpoints)
    special_k = [0, npoints//3, 2*npoints//3, npoints-1]
    labels = ['Γ', 'M', 'K', 'Γ']
    ax1.set_xticks(special_k)
    ax1.set_xticklabels(labels, fontsize=14)
    for k in special_k:
        ax1.axvline(k, color='gray', linestyle='-', linewidth=1, alpha=0.5)

    # 绘制DOS
    ax2.plot(dos, energies, 'b-', linewidth=2)
    ax2.fill_betweenx(energies, 0, dos, where=(energies <= 0),
                      alpha=0.3, color='blue')
    ax2.axhline(0, color='red', linestyle='--', linewidth=2)

    # 设置DOS图属性
    ax2.set_xlabel('DOS (states/eV)', fontsize=14)
    ax2.set_title('Density of States', fontsize=14, fontweight='bold')
    ax2.set_ylim(ylim)
    ax2.grid(True, alpha=0.3, linestyle='--', axis='y')
    ax2.set_xlim(left=0)

    # 隐藏DOS图的y轴标签
    ax2.tick_params(labelleft=False)

    # 总标题
    fig.suptitle('Electronic Structure of Graphene', fontsize=16, fontweight='bold', y=0.98)

    # 保存
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"\n✓ 组合图已保存至: {output_file}\n")

    plt.close()


def plot_brillouin_zone():
    """
    绘制石墨烯的布里渊区和高对称点
    """
    fig, ax = plt.subplots(figsize=(8, 8))

    # 绘制第一布里渊区（六边形）
    angles = np.linspace(0, 2*np.pi, 7)
    bz_x = np.cos(angles + np.pi/6) * 2 / np.sqrt(3)
    bz_y = np.sin(angles + np.pi/6) * 2 / np.sqrt(3)

    ax.plot(bz_x, bz_y, 'k-', linewidth=2, label='1st BZ')
    ax.fill(bz_x, bz_y, alpha=0.1, color='blue')

    # 标记高对称点
    # Γ点 (中心)
    ax.plot(0, 0, 'ro', markersize=12)
    ax.text(0, -0.15, 'Γ', fontsize=16, ha='center', fontweight='bold')

    # M点 (六边形边的中点)
    m_points = [(1/np.sqrt(3), 0), (-1/np.sqrt(3), 0),
                (1/(2*np.sqrt(3)), 0.5), (1/(2*np.sqrt(3)), -0.5),
                (-1/(2*np.sqrt(3)), 0.5), (-1/(2*np.sqrt(3)), -0.5)]

    for i, (mx, my) in enumerate(m_points):
        ax.plot(mx, my, 'bs', markersize=10)
        if i == 0:
            ax.text(mx+0.15, my, 'M', fontsize=16, ha='left', fontweight='bold')

    # K点 (六边形顶点)
    k_points = [(0, 2/np.sqrt(3)), (0, -2/np.sqrt(3)),
                (1, 1/np.sqrt(3)), (1, -1/np.sqrt(3)),
                (-1, 1/np.sqrt(3)), (-1, -1/np.sqrt(3))]

    for i, (kx, ky) in enumerate(k_points):
        ax.plot(kx, ky, 'g^', markersize=10)
        if i == 0:
            ax.text(kx, ky+0.2, 'K', fontsize=16, ha='center', fontweight='bold')

    # 绘制高对称路径
    path_x = [0, 1/np.sqrt(3), 1, 0]
    path_y = [0, 0, 1/np.sqrt(3), 0]
    ax.plot(path_x, path_y, 'r--', linewidth=2, alpha=0.7, label='k-path (Γ-M-K-Γ)')

    # 设置
    ax.set_aspect('equal')
    ax.set_xlabel('k$_x$ (2π/a)', fontsize=14)
    ax.set_ylabel('k$_y$ (2π/a)', fontsize=14)
    ax.set_title('Brillouin Zone of Graphene', fontsize=16, fontweight='bold')
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.legend(frameon=True, loc='upper right')

    # 保存
    output_file = '../docs/brillouin_zone.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"\n✓ 布里渊区图已保存至: {output_file}\n")

    plt.close()


if __name__ == "__main__":
    import os

    # 创建输出目录
    os.makedirs('../results', exist_ok=True)
    os.makedirs('../docs', exist_ok=True)

    print("\n" + "="*60)
    print("石墨烯电子结构可视化")
    print("="*60)

    # 绘制布里渊区
    print("\n1. 绘制布里渊区...")
    plot_brillouin_zone()

    # 可视化晶体结构
    print("2. 可视化晶体结构...")
    try:
        from ase.io import read
        atoms = read('../structures/graphene_unitcell.vasp')
        plot_structure(atoms, '../results/structure.png')
    except Exception as e:
        print(f"   跳过: {e}")

    # 绘制DOS（如果数据存在）
    print("3. 绘制态密度...")
    if os.path.exists('../results/dos.dat'):
        plot_dos(output_file='../results/dos.png')
    else:
        print("   跳过: 未找到DOS数据")

    # 绘制能带（如果数据存在）
    print("4. 绘制能带结构...")
    if os.path.exists('../results/vasp_bands.dat'):
        plot_band_structure(output_file='../results/bands.png')
    else:
        print("   跳过: 未找到能带数据")

    # 绘制组合图
    print("5. 绘制能带和DOS组合图...")
    if (os.path.exists('../results/vasp_bands.dat') and
        os.path.exists('../results/dos.dat')):
        plot_band_and_dos(output_file='../results/band_dos.png')
    else:
        print("   跳过: 数据不完整")

    print("\n" + "="*60)
    print("可视化完成！")
    print("="*60 + "\n")
