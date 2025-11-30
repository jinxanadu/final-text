# main.py
import tempfile
import pandas as pd
import uvicorn
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import FileResponse
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端
import matplotlib.pyplot as plt
import io
from matplotlib import rcParams
import platform

# 根据操作系统自动选择中文字体
system = platform.system()

rcParams['font.sans-serif'] = ['SimHei']
rcParams['axes.unicode_minus'] = False

app = FastAPI(title="招聘数据分析 API")

@app.post("/analyze/salary_by_district")
async def salary_by_district(file: UploadFile = File(...)):
    """
    任务1：按地区统计薪资，并返回Excel文件
    """
    # 验证文件类型
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="仅支持 CSV 文件")

    try:
        # 读取上传的 CSV 文件
        contents = await file.read()
        df = pd.read_csv(io.BytesIO(contents))

        # 检查必要列是否存在
        required_columns = {'district', 'salary'}
        if not required_columns.issubset(df.columns):
            missing = required_columns - set(df.columns)
            raise HTTPException(status_code=400, detail=f"缺少必要列: {missing}")

        # 清理数据：去除空值
        df = df.dropna(subset=['district', 'salary'])

        # 确保 salary 是数值类型
        df['salary'] = pd.to_numeric(df['salary'], errors='coerce')
        df = df.dropna(subset=['salary'])  # 去除无法转换为数字的行

        # 按地区分组统计
        stats = df.groupby('district')['salary'].agg(
            平均值='mean',
            最小值='min',
            最大值='max'
        ).round(2)

        # 创建临时 Excel 文件
        with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp:
            stats.to_excel(tmp.name, index=True)
            tmp_path = tmp.name

        # 返回文件
        return FileResponse(
            path=tmp_path,
            filename="salary_by_district.xlsx",
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理失败: {str(e)}")


@app.post("/analyze/company_count_chart")
async def company_count_chart(file: UploadFile = File(...)):
    """
    任务2：按地区公司数量绘制柱状图，并返回PNG图片
    """
    # 验证文件类型
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="仅支持 CSV 文件")

    try:
        # 读取上传的 CSV 文件
        contents = await file.read()
        df = pd.read_csv(io.BytesIO(contents))

        # 检查必要列是否存在
        required_columns = {'district', 'companyId'}
        if not required_columns.issubset(df.columns):
            missing = required_columns - set(df.columns)
            raise HTTPException(status_code=400, detail=f"缺少必要列: {missing}")

        # 清理数据：去除空值
        df = df.dropna(subset=['district', 'companyId'])

        # 统计各地区公司数量（去重公司）
        # 注意：这里假设同一公司在同一地区只算一次
        company_counts = df.drop_duplicates(['district', 'companyId']).groupby('district').size()

        # 绘制柱状图
        plt.figure(figsize=(12, 6))
        company_counts.plot(kind='bar')
        plt.title('各地区公司数量统计')
        plt.xlabel('地区')
        plt.ylabel('公司数量')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()

        # 保存为临时 PNG 文件
        with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as tmp:
            plt.savefig(tmp.name, dpi=150, bbox_inches='tight')
            tmp_path = tmp.name

        plt.close()  # 释放内存

        # 返回图片
        return FileResponse(
            path=tmp_path,
            filename="company_count_chart.png",
            media_type="image/png"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理失败: {str(e)}")



if __name__ == "__main__":
    uvicorn.run("main:app",reload=True)