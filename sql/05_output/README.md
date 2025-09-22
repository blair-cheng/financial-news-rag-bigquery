# Mirror of History - 增强版导出工具

## 功能概述

增强版5.1脚本提供了两种工作模式：

1. **🚀 增强模式** - 直接执行4.1 SQL查询，自动生成Markdown报告
2. **📄 传统模式** - 处理已有的JSON文件，生成Markdown报告

## 安装依赖

```bash
pip install -r requirements.txt
```

主要依赖：
- `google-cloud-bigquery` - BigQuery客户端
- `pyyaml` - 配置文件支持

## 使用方法

### 🚀 增强模式：一条命令完成推理

```bash
# 基本用法
python3 sql/05_output/01_export_mirror_results_enhanced.py --execute-sql

# 指定目标日期
python3 sql/05_output/01_export_mirror_results_enhanced.py --execute-sql --target-date 2023-02-20

# 指定输出目录
python3 sql/05_output/01_export_mirror_results_enhanced.py --execute-sql --outdir reports/my_analysis

# 指定项目ID和SQL文件
python3 sql/05_output/01_export_mirror_results_enhanced.py --execute-sql --project-id my-project --sql-file sql/04_inference/01_master_inference_query.sql
```

### 📄 传统模式：处理已有JSON

```bash
# 处理已有的JSON结果
python3 sql/05_output/01_export_mirror_results_enhanced.py --json result.json --outdir reports/output
```

## 配置管理

### 环境变量
```bash
export PROJECT_ID=your-project-id
export SQL_FILE=sql/04_inference/01_master_inference_query.sql
```

### 配置文件
脚本会自动从以下文件读取配置：
- `config/database.yaml`
- `config/model_params.yaml` 
- `.env`

### 认证设置
确保Google Cloud认证已配置：
```bash
gcloud auth application-default login
```

## 输出文件

增强模式会生成：
- `mirror_input_prompt_{date}.md` - 输入提示文件
- `mirror_report_{date}.md` - AI生成的战略报告

## 错误处理

### 常见问题

1. **BigQuery客户端未安装**
   ```
   ❌ google-cloud-bigquery not installed
   💡 Install BigQuery client: pip install google-cloud-bigquery
   ```

2. **项目ID未设置**
   ```
   ❌ Please set PROJECT_ID environment variable
   💡 Set PROJECT_ID environment variable or update config files
   ```

3. **认证问题**
   ```
   ❌ Authentication error
   💡 Run: gcloud auth application-default login
   ```

## 工作流程对比

### 传统方式（需要两步）
```bash
# 步骤1: 运行4.1查询
bq query --format=json < sql_file > result.json

# 步骤2: 处理JSON
python3 5.1.py --json result.json
```

### 增强方式（一步完成）
```bash
# 一条命令完成所有操作
python3 01_export_mirror_results_enhanced.py --execute-sql --target-date 2023-02-20
```

## 优势

- ✅ **一键完成** - 无需复杂的shell管道
- ✅ **跨平台** - Windows/Mac/Linux通用
- ✅ **智能配置** - 自动读取项目配置
- ✅ **错误提示** - 清晰的错误信息和解决建议
- ✅ **向后兼容** - 保持原有JSON处理功能
