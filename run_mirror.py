#!/path/to/your/conda/envs/mirror-history/bin/python
"""
Mirror of History - 启动脚本
确保使用正确的conda环境运行
"""

import subprocess
import sys
from pathlib import Path

# 脚本路径
script_path = Path(__file__).parent / "sql" / "05_output" / "01_export_mirror_results_enhanced.py"

if __name__ == "__main__":
    # 使用conda环境的Python解释器
    conda_python = "/path/to/your/conda/envs/mirror-history/bin/python"
    
    # 检查conda环境是否存在
    if Path(conda_python).exists():
        subprocess.run([conda_python, str(script_path)] + sys.argv[1:])
    else:
        print("❌ Conda environment not found!")
        print(f"Expected path: {conda_python}")
        print("Please check your conda installation.")
        sys.exit(1)