import torch
from langchain_community.embeddings import HuggingFaceEmbeddings


def get_embeddings():
    """
    使用 BGE 模型进行文本向量化，自动检测并使用 GPU（如果可用）。
    如果 GPU 不可用，则回退到 CPU。
    """
    model_name = "BAAI/bge-small-zh-v1.5"
    
    # 自动检测 GPU 是否可用
    device = "cuda" if torch.cuda.is_available() else "cpu"
    
    if device == "cuda":
        print(f"✓ 使用 GPU 运行向量化模型（设备: {torch.cuda.get_device_name(0)}）")
    else:
        print("⚠ GPU 不可用，使用 CPU 运行向量化模型")
    
    return HuggingFaceEmbeddings(
        model_name=model_name,
        model_kwargs={"device": device},
    )

