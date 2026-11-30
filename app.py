import streamlit as st
from token_saver import process_file

# 设置网页标题和图标
st.set_page_config(page_title="TokenSaver - 节省大模型Token", page_icon="📉")

st.title("TokenSaver")
st.markdown("专为大模型设计的上下文压缩神器。**上传文件，一键去除冗余，节省你的 Token。**")

# 文件上传组件
uploaded_file = st.file_uploader("支持 PDF, JS, CSS, TXT 等格式（拖拽即可）")

if uploaded_file is not None:
    # 读取文件字节
    file_bytes = uploaded_file.read()
    
    with st.spinner("正在疯狂压缩..."):
        processed_text, stats = process_file(uploaded_file.name, file_bytes)
        
    if processed_text is None:
        st.error(stats)
    else:
        # 炫酷的统计卡片
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        col1.metric("压缩前", f"{stats['orig_tokens']:,} tokens")
        col2.metric("压缩后", f"{stats['new_tokens']:,} tokens")
        col3.metric("Token 节省率", f"{stats['saved_percent']:.1f}%", delta=f"{stats['orig_tokens'] - stats['new_tokens']} saved", delta_color="normal")
        
        # 显示结果
        st.success("处理完成！直接复制下方内容发送给 AI 即可。")
        
        # 判断代码高亮语言
        lang = 'javascript' if uploaded_file.name.endswith(('.js', '.json')) else 'text'
        if uploaded_file.name.endswith('.css'): lang = 'css'
        if uploaded_file.name.endswith('.html'): lang = 'html'
        
        st.code(processed_text, language=lang)
        
        # 一键下载按钮
        st.download_button(
            label="下载压缩后的文件",
            data=processed_text,
            file_name=f"minified_{uploaded_file.name}.txt",
            mime="text/plain"
        )