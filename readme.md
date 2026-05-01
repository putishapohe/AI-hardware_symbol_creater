# 🧠 AI Symbol Generator

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Status: Alpha](https://img.shields.io/badge/status-alpha-orange)](https://github.com/yourname/ai-symbol-generator)

**AI Symbol Generator** 是一个自动化工具，能够从器件数据手册（datasheet）中智能提取封装尺寸、引脚映射和机械结构信息，并调用大语言模型（LLM）生成适用于主流 EDA 软件的原理图符号、PCB 封装以及 3D 模型。

> 💡 告别手动创建 symbol 的繁琐工作，让 AI 帮你完成从 datasheet 到设计库的全流程。

---

## ✨ 特性

- 🔍 **智能爬虫**：根据型号自动从多家厂商或聚合网站获取数据手册（PDF）。
- 🧩 **专用小模型**：经过微调的轻量模型，精准识别数据手册中的引脚排列表、封装尺寸图、机械结构页。
- 🤖 **大语言模型驱动**：将结构化信息转换为代码或脚本，驱动 EDA 工具自动生成 symbol。
- 🖨️ **多 EDA 支持**：  
  - Cadence Allegro (SKILL / Python)  
  - KiCad (Python + `.kicad_sym` / footprint generator)  
  - Altium Designer (Delphi script / OutJob)  
  - 3D 模型输出 (STEP, STL)  
- 📦 **一键输出**：原理图符号、PCB footprint、3D 模型（含预览图）。

---

## 🏗️ 项目架构

```text
[器件型号]  
   │  
   ▼  
[Web Crawler] ──► PDF Datasheet  
   │  
   ▼  
[小模型推理] ──► 结构尺寸 / 引脚表 / 封装插图 → JSON  
   │  
   ▼  
[LLM 解析 + 决策] ──► 生成 EDA 脚本或中间格式  
   │  
   ├──► Cadence 脚本  
   ├──► KiCad 脚本  
   ├──► Altium 脚本  
   └──► 3D 模型生成辅助  
   │  
   ▼  
[EDA 工具调用] ──► 最终 Symbol / Footprint / 3D 模型# AI-hardware_symbol_creater
