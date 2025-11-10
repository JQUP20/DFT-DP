# 石墨烯DFT计算教程

本教程将指导您完成石墨烯的完整DFT计算流程。

## 前置准备

### 1. 安装依赖

```bash
cd DFT-DP
pip install -r requirements.txt
```

### 2. 选择DFT计算引擎

**选项A: GPAW（推荐用于学习）**

```bash
pip install gpaw
```

**选项B: VASP（推荐用于研究）**

需要VASP许可证和安装。本教程将生成VASP输入文件。

## 教程1: 快速开始

### 运行完整工作流程

```bash
cd examples
python complete_workflow.py
```

这将：
1. 生成石墨烯晶体结构
2. 创建VASP输入文件
3. 创建能带计算输入
4. 生成布里渊区图示
5. 显示下一步操作说明

## 教程2: 逐步计算（VASP）

### 步骤1: 生成结构

```bash
cd src
python graphene_structure.py
```

输出：
- `structures/graphene_unitcell.vasp`
- `structures/graphene_unitcell.cif`
- `structures/graphene_unitcell.xyz`
- `structures/graphene_2x2.vasp` (2×2超胞)

### 步骤2: 检查结构

使用可视化工具查看结构：

```bash
# 使用ASE
ase gui ../structures/graphene_unitcell.vasp

# 或使用VESTA等其他软件
```

### 步骤3: 自洽计算

```bash
# 生成VASP输入文件
python dft_calculation.py

# 进入计算目录
cd ../vasp_scf

# 运行VASP（根据您的系统调整命令）
vasp_std
# 或使用集群提交系统
```

### 步骤4: 检查收敛性

```bash
# 检查能量收敛
grep "free energy" OUTCAR | tail -20

# 检查受力
grep "TOTAL-FORCE" OUTCAR -A 3

# 查看完整输出
less OUTCAR
```

预期结果：
- 自洽循环应在10-30步收敛
- 每个原子的受力应接近0（如果做了结构优化）

### 步骤5: 能带结构计算

```bash
cd ../src
python band_structure.py

cd ../vasp_bands
cp ../vasp_scf/CHGCAR .
cp ../vasp_scf/POTCAR .  # 如果需要

# 运行VASP能带计算（非自洽）
vasp_std
```

### 步骤6: 结果可视化

```bash
cd ../src
python visualize.py
```

输出图像在 `results/` 目录：
- `dos.png` - 态密度
- `bands.png` - 能带结构
- `band_dos.png` - 组合图
- `structure.png` - 晶体结构

## 教程3: 逐步计算（GPAW）

### 步骤1: 结构生成（同上）

```bash
cd src
python graphene_structure.py
```

### 步骤2: 自洽计算

创建计算脚本 `run_scf.py`:

```python
from ase.io import read
from dft_calculation import run_gpaw_scf, analyze_bandgap, calculate_dos

# 读取结构
atoms = read('../structures/graphene_unitcell.vasp')

# 运行自洽计算
calc = run_gpaw_scf(
    atoms,
    kpts=(12, 12, 1),  # k点网格
    ecut=500,          # 截断能 (eV)
    xc='PBE'           # 交换关联泛函
)

# 分析带隙
bandgap = analyze_bandgap(calc)

# 计算DOS
energies, dos = calculate_dos(calc)

print(f"\n计算完成！带隙 = {bandgap:.4f} eV")
```

运行：

```bash
python run_scf.py
```

### 步骤3: 能带计算

创建脚本 `run_bands.py`:

```python
from ase.io import read
from band_structure import calculate_band_structure_gpaw

atoms = read('../structures/graphene_unitcell.vasp')
bs = calculate_band_structure_gpaw(
    atoms,
    gpw_file='../results/graphene_gs.gpw',
    npoints=100
)
```

运行：

```bash
python run_bands.py
```

### 步骤4: 可视化

```bash
python visualize.py
```

## 教程4: 参数收敛性测试

### k点收敛性

创建脚本 `test_kpoints.py`:

```python
from ase.io import read
from dft_calculation import run_gpaw_scf
import numpy as np

atoms = read('../structures/graphene_unitcell.vasp')

kpoint_list = [(4,4,1), (6,6,1), (8,8,1), (12,12,1), (16,16,1)]
energies = []

for kpts in kpoint_list:
    print(f"\n测试 k点: {kpts}")
    calc = run_gpaw_scf(atoms, kpts=kpts, ecut=500)
    energy = atoms.get_potential_energy()
    energies.append(energy)
    print(f"能量: {energy:.6f} eV")

# 分析收敛性
print("\n" + "="*50)
print("k点收敛性分析")
print("="*50)
for kpts, E in zip(kpoint_list, energies):
    print(f"{kpts}: {E:.6f} eV, ΔE = {(E-energies[-1])*1000:.3f} meV")
```

### 截断能收敛性

创建脚本 `test_ecut.py`:

```python
from ase.io import read
from dft_calculation import run_gpaw_scf
import numpy as np

atoms = read('../structures/graphene_unitcell.vasp')

ecut_list = [300, 400, 500, 600, 700]
energies = []

for ecut in ecut_list:
    print(f"\n测试截断能: {ecut} eV")
    calc = run_gpaw_scf(atoms, kpts=(12,12,1), ecut=ecut)
    energy = atoms.get_potential_energy()
    energies.append(energy)
    print(f"能量: {energy:.6f} eV")

# 分析收敛性
print("\n" + "="*50)
print("截断能收敛性分析")
print("="*50)
for ec, E in zip(ecut_list, energies):
    print(f"{ec} eV: {E:.6f} eV, ΔE = {(E-energies[-1])*1000:.3f} meV")
```

## 教程5: 结果分析

### 分析能带结构

特征检查：

1. **狄拉克点**: 在K点处价带和导带应相交
2. **线性色散**: K点附近应呈现线性关系
3. **对称性**: 能带应沿Γ-M-K-Γ路径对称

### 分析态密度

特征检查：

1. **费米能级**: DOS在费米能级附近应接近0
2. **π能带**: 在±3 eV范围的DOS峰
3. **σ能带**: 在±6 eV范围的DOS峰

### 提取数据

VASP能带数据：

```python
import numpy as np

# 读取能带数据
data = np.loadtxt('../results/vasp_bands.dat')
kpoints = data[:, 0]
eigenvalues = data[:, 1:]

# 找到费米能级附近的能带
fermi_bands = eigenvalues[:, np.abs(eigenvalues[0]) < 5]

# 提取K点处的能量
k_point_idx = len(kpoints) * 2 // 3  # K点位置
k_energies = eigenvalues[k_point_idx, :]

print(f"K点能量: {k_energies}")
```

## 教程6: 常见问题解决

### 问题1: 计算不收敛

**可能原因**:
- k点网格太粗
- 截断能太低
- 混合参数不合适

**解决方法**:
```python
# 增加k点密度
calc = run_gpaw_scf(atoms, kpts=(16,16,1), ...)

# 增加截断能
calc = run_gpaw_scf(atoms, ecut=600, ...)

# 调整收敛标准
calc = run_gpaw_scf(atoms, convergence={'energy': 0.001}, ...)
```

### 问题2: 带隙不为零

石墨烯理论上是零带隙半导体，但DFT计算可能出现小的带隙（< 0.01 eV）。

**原因**:
- 数值误差
- k点采样不足
- 泛函选择

**解决方法**:
- 增加k点密度
- 确保k点包含K点
- 使用更高级的方法（GW、HSE等）

### 问题3: 内存不足

**解决方法**:
```python
# 使用实空间模式（GPAW）
from gpaw import GPAW

calc = GPAW(
    mode='fd',      # 实空间有限差分
    h=0.18,         # 网格间距
    ...
)

# 或减小系统尺寸
# 使用原胞而非超胞
```

## 下一步学习

1. **结构优化**: 优化石墨烯的几何结构
2. **应变效应**: 研究应变对电子结构的影响
3. **掺杂**: 研究掺杂原子的影响
4. **双层石墨烯**: 计算双层系统
5. **光学性质**: 使用BSE计算激子
6. **声子**: 计算振动模式

## 参考资料

- [ASE教程](https://wiki.fysik.dtu.dk/ase/tutorials/tutorials.html)
- [GPAW教程](https://wiki.fysik.dtu.dk/gpaw/tutorials/tutorials.html)
- [VASP手册](https://www.vasp.at/wiki/index.php/The_VASP_Manual)
- [Materials Project](https://materialsproject.org/)
- 理论背景: 查看 `docs/theory.md`
