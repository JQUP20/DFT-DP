# 二维材料的第一性原理计算：单层石墨烯的电子结构与带隙

本项目使用密度泛函理论（DFT）计算单层石墨烯的电子结构，包括能带结构、态密度和带隙分析。

## 项目概述

石墨烯是一种由碳原子以sp²杂化形成的二维蜂窝状晶格材料，具有独特的电子性质：
- 零带隙半导体（半金属）
- 在K点附近具有线性色散关系（狄拉克锥）
- 高载流子迁移率

本项目提供完整的DFT计算工作流程，从结构生成到电子性质分析和可视化。

## 项目结构

```
DFT-DP/
├── README.md                 # 项目说明
├── requirements.txt          # Python依赖
├── src/                      # 源代码
│   ├── graphene_structure.py # 晶体结构生成
│   ├── dft_calculation.py    # DFT自洽计算
│   ├── band_structure.py     # 能带结构计算
│   └── visualize.py          # 结果可视化
├── structures/               # 晶体结构文件
├── docs/                     # 文档
├── examples/                 # 示例和教程
├── results/                  # 计算结果
└── tests/                    # 测试文件
```

## 安装依赖

### 基本依赖

```bash
pip install -r requirements.txt
```

### DFT计算引擎

#### 选项1: GPAW (推荐用于学习)

GPAW是一个基于Python的开源DFT代码：

```bash
pip install gpaw
```

详细安装说明: https://wiki.fysik.dtu.dk/gpaw/install.html

#### 选项2: VASP (推荐用于研究)

VASP是商业DFT软件，需要购买许可证。本项目提供VASP输入文件生成脚本。

## 使用方法

### 1. 生成石墨烯晶体结构

```bash
cd src
python graphene_structure.py
```

这将生成：
- `structures/graphene_unitcell.vasp` - 原胞结构（VASP格式）
- `structures/graphene_unitcell.cif` - 原胞结构（CIF格式）
- `structures/graphene_unitcell.xyz` - 原胞结构（XYZ格式）
- `structures/graphene_2x2.vasp` - 2×2超胞（可选）

### 2. DFT自洽计算

#### 使用GPAW

```bash
python dft_calculation.py
```

或在Python脚本中：

```python
from ase.io import read
from dft_calculation import run_gpaw_scf, analyze_bandgap, calculate_dos

# 读取结构
atoms = read('../structures/graphene_unitcell.vasp')

# 运行自洽计算
calc = run_gpaw_scf(atoms, kpts=(12, 12, 1), ecut=500)

# 分析带隙
bandgap = analyze_bandgap(calc)

# 计算DOS
energies, dos = calculate_dos(calc)
```

#### 使用VASP

```bash
python dft_calculation.py
```

这将在`vasp_inputs/`目录生成VASP输入文件（POSCAR, INCAR, KPOINTS）。
然后在该目录运行VASP：

```bash
cd vasp_inputs
vasp_std  # 或使用您的VASP命令
```

### 3. 能带结构计算

#### 使用GPAW

```python
from band_structure import calculate_band_structure_gpaw

bs = calculate_band_structure_gpaw(atoms)
```

#### 使用VASP

```bash
python band_structure.py
```

这将生成能带计算的VASP输入文件（在`vasp_bands/`目录）。

### 4. 结果可视化

```bash
python visualize.py
```

这将生成：
- 布里渊区图示
- 晶体结构图
- 态密度图
- 能带结构图
- 能带和DOS组合图

## 计算参数

### 默认DFT参数

- **交换关联泛函**: PBE (GGA)
- **k点网格**: 12×12×1 (Γ-centered)
- **平面波截断能**: 500 eV
- **能量收敛**: 10⁻⁴ eV
- **Fermi展宽**: 0.1 eV (Fermi-Dirac)

### 石墨烯结构参数

- **晶格常数**: a = 2.46 Å
- **C-C键长**: 1.42 Å
- **真空层厚度**: 15 Å (z方向)

## 理论背景

### 密度泛函理论 (DFT)

DFT是一种量子力学计算方法，将多体问题简化为单粒子问题，通过求解Kohn-Sham方程获得体系的电子结构：

```
[-ħ²/2m ∇² + V_eff(r)] ψ_i(r) = ε_i ψ_i(r)
```

其中有效势包括：
- 外势（离子-电子相互作用）
- Hartree势（电子-电子经典库仑相互作用）
- 交换关联势（量子多体效应）

### 石墨烯的电子结构特点

1. **狄拉克锥**: 在K和K'点附近，价带和导带呈线性相交，形成狄拉克锥
2. **零带隙**: 理论上石墨烯是零带隙半导体（实际DFT计算可能略有偏差）
3. **π和σ能带**: sp²杂化产生面内σ键和垂直的π键

### 高对称点

- **Γ点** (0, 0, 0): 布里渊区中心
- **M点** (1/2, 0, 0): 六边形边的中点
- **K点** (1/3, 1/3, 0): 六边形顶点，狄拉克点位置

## 预期结果

### 能带结构

- 在费米能级附近应观察到线性色散关系
- K点处价带和导带相交（狄拉克点）
- 能带宽度约为20-25 eV

### 态密度

- 费米能级处DOS接近于零
- 在±3 eV范围内DOS较低（π和π*能带）
- 在±6 eV附近有明显的峰（σ能带）

### 带隙

- 理论带隙: 0 eV
- DFT-PBE计算: 通常 < 0.01 eV (数值误差范围内)

## 常见问题

### 1. GPAW安装失败

如果GPAW安装遇到问题，可以尝试：
- 使用conda: `conda install -c conda-forge gpaw`
- 使用预编译包
- 参考GPAW官方文档

### 2. 计算时间过长

可以调整计算参数：
- 减小k点网格（如 8×8×1）
- 降低截断能（如 400 eV）
- 使用更粗的网格间距（实空间模式）

### 3. VASP POTCAR文件

VASP的赝势文件(POTCAR)需要从VASP许可证获得，本项目不包含此文件。

## 进阶功能

### 修改晶格常数

```python
from graphene_structure import create_graphene_structure

# 使用不同的晶格常数
atoms = create_graphene_structure(a=2.50, vacuum=20.0)
```

### 超胞计算

```python
from graphene_structure import create_supercell

# 创建3×3超胞
supercell = create_supercell(atoms, nx=3, ny=3)
```

### 自定义k点路径

修改 `band_structure.py` 中的高对称点定义。

## 参考文献

1. Hohenberg, P. & Kohn, W. Inhomogeneous Electron Gas. Phys. Rev. 136, B864–B871 (1964).
2. Kohn, W. & Sham, L. J. Self-Consistent Equations Including Exchange and Correlation Effects. Phys. Rev. 140, A1133–A1138 (1965).
3. Castro Neto, A. H. et al. The electronic properties of graphene. Rev. Mod. Phys. 81, 109–162 (2009).
4. Novoselov, K. S. et al. Electric Field Effect in Atomically Thin Carbon Films. Science 306, 666–669 (2004).

## 扩展阅读

- [GPAW文档](https://wiki.fysik.dtu.dk/gpaw/)
- [ASE文档](https://wiki.fysik.dtu.dk/ase/)
- [VASP手册](https://www.vasp.at/wiki/index.php/The_VASP_Manual)
- [Materials Project](https://materialsproject.org/)

## 作者与许可

本项目用于教学和研究目的，遵循MIT许可证。

## 贡献

欢迎提交Issues和Pull Requests！

## 致谢

感谢以下开源项目：
- ASE (Atomic Simulation Environment)
- GPAW
- NumPy, SciPy, Matplotlib
