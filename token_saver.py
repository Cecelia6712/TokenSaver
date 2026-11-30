import re
import io
from collections import Counter
import pypdf
import tiktoken

# ==========================================
# 1. 核心注册器 (高内聚低耦合的基石)
# ==========================================
EXTRACTORS = {}
PROCESSORS = {}

def register_extractor(*exts):
    def decorator(cls):
        for ext in exts:
            EXTRACTORS[ext.lower()] = cls()
        return cls
    return decorator

def register_processor(name):
    def decorator(cls):
        PROCESSORS[name] = cls()
        return cls
    return decorator

# ==========================================
# 2. 提取器插件 (只管怎么把文件变成文本)
# ==========================================
class BaseExtractor:
    def extract(self, file_bytes: bytes) -> str:
        raise NotImplementedError

# 【修复点】：加上了 .js 和 .css
@register_extractor(".txt", ".md", ".csv", ".json", ".html", ".js", ".css")
class TextExtractor(BaseExtractor):
    def extract(self, file_bytes: bytes) -> str:
        return file_bytes.decode("utf-8", errors="ignore")

@register_extractor(".pdf")
class PDFExtractor(BaseExtractor):
    def extract(self, file_bytes: bytes) -> str:
        reader = pypdf.PdfReader(io.BytesIO(file_bytes))
        return "\n".join([(page.extract_text() or "") for page in reader.pages])

# ==========================================
# 3. 处理器插件 (只管怎么把文本变短)
# ==========================================
class BaseProcessor:
    def process(self, content: str) -> str:
        raise NotImplementedError

@register_processor("text")
class TextCleaner(BaseProcessor):
    def process(self, content: str) -> str:
        content = content.strip()
        
        # 1. 干掉分页符和学校名字
        content = re.sub(r'-+\s*第\s*\d+\s*页\s*-+', '', content)
        content = re.sub(r'YANBIAN U NIVERSITY', '', content, flags=re.IGNORECASE)
        
        # 2. 强行断句
        content = re.sub(r'(\d+\.\d+)', r'\n\1\n', content) 
        content = re.sub(r'([。！？；?!;])', r'\1\n', content)
        
        # 3. 按行切分，干掉重复的目录
        lines = content.split('\n')
        line_counts = Counter([line.strip() for line in lines if line.strip()])
        
        cleaned_lines = []
        for line in lines:
            stripped = line.strip()
            if not stripped: continue
            if re.fullmatch(r'\d+\.\d+', stripped): continue
            if len(re.sub(r'[^\w\u4e00-\u9fa5]', '', stripped)) <= 1: continue
            if line_counts[stripped] >= 2 and len(stripped) >= 4: continue
            cleaned_lines.append(stripped)
            
        content = ''.join(cleaned_lines)
        
        # 4. 极限压缩文本
        content = content.replace('\n', '').replace('\r', '')
        content = re.sub(r'(?<=[\u4e00-\u9fa5])\s+(?=[\u4e00-\u9fa5])', '', content)
        content = re.sub(r'(?<=[a-zA-Z0-9])\s+(?=[\u4e00-\u9fa5])', '', content)
        content = re.sub(r'(?<=[\u4e00-\u9fa5])\s+(?=[a-zA-Z0-9])', '', content)
        content = re.sub(r'\s*([;:.,=+\-*/<>\(\)\[\]\{\}\|\&\!])\s*', r'\1', content)
        content = re.sub(r'[ \t]+', ' ', content)
        
        return content

@register_processor("code")
class CodeMinifier(BaseProcessor):
    def process(self, content: str) -> str:
        strings = []
        def replacer(match):
            strings.append(match.group(0))
            return f"__STR_{len(strings)-1}__"
        string_pattern = r'("(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|`(?:\\.|[^`\\])*`)'
        content = re.sub(string_pattern, replacer, content)
        content = re.sub(r'/\*[\s\S]*?\*/', '', content) # 去块注释
        content = re.sub(r'(?<!:)\/\/.*', '', content)  # 去行注释
        content = re.sub(r'\s+', ' ', content)          # 压缩空白
        content = re.sub(r'\s*([\{\}\(\)\[\];,=:\+\-\*\/\<\>])\s*', r'\1', content) # 去符号空格
        for i, s in enumerate(strings):
            content = content.replace(f"__STR_{i}__", s)
        return content.strip()

# ==========================================
# 4. 统一处理接口
# ==========================================
def process_file(filename: str, file_bytes: bytes):
    ext = "." + filename.split(".")[-1].lower()
    
    if ext not in EXTRACTORS:
        return None, f"暂不支持 {ext} 格式，请等待后续更新。"
    
    # 1. 提取文本
    raw_content = EXTRACTORS[ext].extract(file_bytes)
    
    # 2. 智能选择处理器
    if ext in [".js", ".css", ".json", ".html"]:
        processor = PROCESSORS["code"]
    else:
        processor = PROCESSORS["text"]
        
    processed_content = processor.process(raw_content)
    
    # 3. 计算 Token
    try:
        encoder = tiktoken.get_encoding("cl100k_base")
        orig_tokens = len(encoder.encode(raw_content))
        new_tokens = len(encoder.encode(processed_content))
    except Exception:
        orig_tokens = len(raw_content) // 3
        new_tokens = len(processed_content) // 3

    return processed_content, {
        "orig_tokens": orig_tokens,
        "new_tokens": new_tokens,
        "saved_percent": (1 - new_tokens / orig_tokens) * 100 if orig_tokens > 0 else 0
    }