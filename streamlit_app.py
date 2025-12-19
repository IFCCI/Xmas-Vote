import streamlit as st
import pandas as pd
import plotly.express as px

# --- 1. 初始化全局共享“数据库” ---
# 这个装饰器确保所有用户访问的是同一个 list 对象
@st.cache_resource
def get_global_db():
    return []  # 这是一个存在服务器内存里的列表

db = get_global_db()

# --- 2. 页面配置与主题 ---
st.set_page_config(page_title="IFCCI Xmas Vote", page_icon="🎄")
st.snow()

st.markdown("""
    <style>
    .main { background-color: #fcfaf7; }
    h1 { color: #d42426; }
    </style>
    """, unsafe_allow_html=True)

st.title("🎄 IFCCI Christmas Party 2025")
st.subheader("Christmas Voting System 🎁")

# 候选人名单
names = [
    "Dato' Kingston", "Datin Paris", "Wena", "Zi Qing", "Zhen Hao",
    "Jeffrey", "Klain", "Daniel Ang", "Dicken", "Kimberly",
    "Hanshon", "Cassey", "Bryan", "Melissa", "Cosmo", "Yuan Ni"
]

# --- 3. 投票逻辑 ---
with st.container():
    st.write("### 🗳️ 请投票")
    
    # 获取已经投过票的人员名单（简单防重复）
    voted_users = [v['Voter'] for v in db]
    
    with st.form("vote_form"):
        voter = st.selectbox("你是谁？ (Your Name)", [""] + names)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            cat1 = st.selectbox("👗 Best Festive Outfit", [""] + names)
        with col2:
            cat2 = st.selectbox("🎮 Game King", [""] + names)
        with col3:
            cat3 = st.selectbox("❤️ Crowd Favourite", [""] + names)
        
        submit = st.form_submit_button("提交投票 🚀")
        
        if submit:
            if not voter:
                st.error("请输入你的名字！")
            elif voter in voted_users:
                st.warning(f"⚠️ {voter}，你已经投过票了，不能重复投票哦！")
            elif voter in [cat1, cat2, cat3]:
                st.error("🚫 嘿！不能投给自己哦！")
            elif "" in [cat1, cat2, cat3]:
                st.warning("请完成所有项目的投票。")
            else:
                # 存入全局变量
                db.append({"Voter": voter, "Category": "Best Festive Outfit", "Candidate": cat1})
                db.append({"Voter": voter, "Category": "Game King", "Candidate": cat2})
                db.append({"Voter": voter, "Category": "Crowd Favourite", "Candidate": cat3})
                st.success("投票成功！圣诞快乐！🎅")
                st.balloons()

# --- 4. 实时结果展示 ---
st.divider()
st.header("📊 Live Results")

if not db:
    st.info("目前还没有人投票，快来抢沙发！")
else:
    df = pd.DataFrame(db)
    c1, c2, c3 = st.columns(3)
    cats = ["Best Festive Outfit", "Game King", "Crowd Favourite"]
    display_cols = [c1, c2, c3]
    
    for i, cat in enumerate(cats):
        with display_cols[i]:
            st.write(f"**{cat}**")
            cat_data = df[df['Category'] == cat]
            if not cat_data.empty:
                counts = cat_data['Candidate'].value_counts().reset_index()
                counts.columns = ['Name', 'Votes']
                fig = px.bar(counts, x='Votes', y='Name', orientation='h', 
                             color='Votes', color_continuous_scale='Reds')
                fig.update_layout(showlegend=False, height=300, margin=dict(l=0,r=0,t=0,b=0))
                st.plotly_chart(fig, use_container_width=True)

# --- 5. 隐藏后台 (Admin Panel) ---
st.sidebar.markdown("---")
admin_pwd = st.sidebar.text_input("Admin Access", type="password", placeholder="输入密码查看后台")

if admin_pwd == "IFCCI2025": # 这里设置你的后台密码
    st.sidebar.success("密码正确")
    st.divider()
    st.header("🔑 管理员后台")
    
    if db:
        admin_df = pd.DataFrame(db)
        st.write("### 原始投票记录")
        st.dataframe(admin_df)
        
        # 导出按钮
        csv = admin_df.to_csv(index=False).encode('utf-8')
        st.download_button("下载 Excel/CSV 结果", data=csv, file_name="votes.csv", mime="text/csv")
        
        # 清空按钮
        if st.button("🚨 清空所有投票数据"):
            db.clear()
            st.rerun()
    else:
        st.write("暂无数据")