# 项目概览

## 项目名称
二维材料的第一性原理计算：DFT计算单层石墨烯的电子结构与带隙

## 项目描述
本项目使用密度泛函理论（DFT）计算单层石墨烯的电子结构，包括能带结构、态密度和带隙分析。提供完整的计算工作流程，从结构生成到结果可视化。

## 主要功能

### 1. 晶体结构生成 (`src/graphene_structure.py`)
- 生成单层石墨烯原胞结构
- 创建超胞结构
- 支持多种文件格式输出（VASP, CIF, XYZ）
- 打印详细结构信息

### 2. DFT自洽计算 (`src/dft_calculation.py`)
- 支持GPAW和VASP两种DFT代码
- 自洽电子结构计算
- 态密度(DOS)计算
- 带隙分析
- 自动生成VASP输入文件

### 3. 能带结构计算 (`src/band_structure.py`)
- 沿高对称k点路径(Γ-M-K-Γ)计算能带
- 支持GPAW和VASP
- 自动生成能带计算输入文件
- 提取和处理能带数据

### 4. 结果可视化 (`src/visualize.py`)
- 绘制能带结构图
- 绘制电子态密度图
- 绘制能带和DOS组合图
- 绘制布里渊区示意图
- 可视化晶体结构

### 5. 完整工作流程 (`examples/complete_workflow.py`)
- 一键运行完整计算流程
- 自动生成所有必需文件
- 提供下一步操作指导

## 文件结构

```
DFT-DP/
├── README.md                    # 项目主文档
├── LICENSE                      # MIT许可证
├── requirements.txt             # Python依赖
├── PROJECT_OVERVIEW.md          # 本文件
├── .gitignore                   # Git忽略文件
│
├── src/                         # 源代码目录
│   ├── graphene_structure.py   # 结构生成
│   ├── dft_calculation.py      # DFT计算
│   ├── band_structure.py       # 能带计算
│   └── visualize.py            # 可视化工具
│
├── docs/                        # 文档目录
│   ├── theory.md               # 理论背景（DFT, 石墨烯）
│   └── tutorial.md             # 详细教程
│
├── examples/                    # 示例目录
│   └── complete_workflow.py    # 完整工作流程
│
├── tests/                       # 测试目录
│   └── test_structure.py       # 结构生成测试
│
├── structures/                  # 结构文件输出（运行后生成）
├── results/                     # 计算结果输出（运行后生成）
└── vasp_*/                      # VASP计算目录（运行后生成）
```

## 技术栈

- **编程语言**: Python 3.7+
- **核心库**:
  - NumPy (数值计算)
  - SciPy (科学计算)
  - Matplotlib (可视化)
  - ASE (原子模拟环境)
- **DFT引擎**:
  - GPAW (开源，Python接口)
  - VASP (商业，通过ASE接口)

## 理论基础

### 密度泛函理论(DFT)
- Hohenberg-Kohn定理
- Kohn-Sham方程
- 交换关联泛函(PBE-GGA)
- 平面波基组
- 赝势方法

### 石墨烯性质
- 二维蜂窝状晶格
- sp²杂化
- 零带隙半导体/半金属
- 狄拉克锥（K点）
- 高载流子迁移率

## 计算参数

### 默认设置
- **晶格常数**: a = 2.46 Å
- **真空层**: 15 Å (z方向)
- **交换关联泛函**: PBE (GGA)
- **k点网格**: 12×12×1
- **截断能**: 500 eV
- **能量收敛**: 10⁻⁴ eV

### k点路径
- **高对称点**: Γ-M-K-Γ
- **每段点数**: 40-100

## 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 运行完整工作流程
```bash
cd examples
python complete_workflow.py
```

### 3. 查看结果
- 结构文件: `structures/`
- 计算结果: `results/`
- 可视化图形: `results/*.png`

## 预期结果

### 能带结构
- K点处价带和导带相交（狄拉克点）
- 线性色散关系（狄拉克锥）
- 带隙 ≈ 0 eV（数值误差范围内）

### 态密度
- 费米能级处DOS ≈ 0
- ±3 eV范围内有π/π*能带峰
- ±6 eV范围内有σ能带峰

## 应用场景

### 教学
- DFT方法学习
- 二维材料电子结构
- 第一性原理计算实践

### 研究
- 石墨烯基础性质研究
- 方法学测试基准
- 扩展到其他二维材料

## 扩展方向

1. **结构优化**: 原子位置和晶格常数优化
2. **应变效应**: 研究应变对电子结构的影响
3. **掺杂**: N掺杂、B掺杂等
4. **缺陷**: 点缺陷、边界等
5. **多层**: 双层、三层石墨烯
6. **其他2D材料**: h-BN, MoS₂, 黑磷等
7. **光学性质**: 介电函数、吸收谱
8. **声子**: 振动模式、热学性质
9. **输运**: 载流子迁移率

## 参考文献

### DFT方法
1. Hohenberg & Kohn, Phys. Rev. 136, B864 (1964)
2. Kohn & Sham, Phys. Rev. 140, A1133 (1965)
3. Perdew et al., Phys. Rev. Lett. 77, 3865 (1996)

### 石墨烯
4. Novoselov et al., Science 306, 666 (2004)
5. Castro Neto et al., Rev. Mod. Phys. 81, 109 (2009)

### 计算工具
6. ASE: https://wiki.fysik.dtu.dk/ase/
7. GPAW: https://wiki.fysik.dtu.dk/gpaw/
8. VASP: https://www.vasp.at/

## 维护与贡献

- **版本**: 1.0.0
- **许可证**: MIT
- **贡献**: 欢迎提交Issues和Pull Requests

## 联系方式

如有问题或建议，请通过GitHub Issues联系。

---

*最后更新: 2024年11月*
