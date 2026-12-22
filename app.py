
import math
import requests
import pandas as pd
import streamlit as st
import plotly.express as px
from datetime import date

st.set_page_config(page_title="Football Trading Analytics", page_icon="⚽", layout="wide")
st.title("⚽ Football Trading Analytics")
st.caption("বাংলা | Personal Free Edition | Probability • Fair Odds • Asian Handicap • EV")

with st.sidebar:
    st.header("⚙️ সেটিংস")
    st.write("API ব্যবহার ঐচ্ছিক। API Key না থাকলেও Manual Analysis কাজ করবে।")
    api_key = st.text_input("API-Football Key (ঐচ্ছিক)", type="password")
    st.caption("API key কখনো অন্যের সঙ্গে শেয়ার করবেন না।")
    st.divider()
    st.caption("মডেল: Independent Poisson score matrix")

st.subheader("১. ম্যাচের তথ্য")
c1,c2=st.columns(2)
with c1:
    home=st.text_input("Home Team", "Team A")
    home_xg=st.number_input("Home Expected Goals (λ)", min_value=0.05,max_value=6.0,value=1.65,step=0.05)
with c2:
    away=st.text_input("Away Team", "Team B")
    away_xg=st.number_input("Away Expected Goals (λ)", min_value=0.05,max_value=6.0,value=0.95,step=0.05)

max_goals=st.slider("স্কোর ম্যাট্রিক্সের সর্বোচ্চ গোল",5,10,8)
def pois(lam,k):
    return math.exp(-lam)*lam**k/math.factorial(k)

matrix=[[pois(home_xg,i)*pois(away_xg,j) for j in range(max_goals+1)] for i in range(max_goals+1)]
total=sum(map(sum,matrix))
matrix=[[v/total for v in row] for row in matrix]
p_home=sum(matrix[i][j] for i in range(max_goals+1) for j in range(max_goals+1) if i>j)
p_draw=sum(matrix[i][j] for i in range(max_goals+1) for j in range(max_goals+1) if i==j)
p_away=1-p_home-p_draw
p_over25=sum(matrix[i][j] for i in range(max_goals+1) for j in range(max_goals+1) if i+j>=3)
p_btts=sum(matrix[i][j] for i in range(1,max_goals+1) for j in range(1,max_goals+1))
st.subheader("২. Match Prediction")
m1,m2,m3,m4,m5=st.columns(5)
m1.metric("Home Win",f"{p_home:.1%}")
m2.metric("Draw",f"{p_draw:.1%}")
m3.metric("Away Win",f"{p_away:.1%}")
m4.metric("Over 2.5",f"{p_over25:.1%}")
m5.metric("BTTS Yes",f"{p_btts:.1%}")

score_rows=[]
for i in range(max_goals+1):
    for j in range(max_goals+1):
        score_rows.append({"স্কোর":f"{i}-{j}","সম্ভাবনা":matrix[i][j]})
score_df=pd.DataFrame(score_rows).sort_values("সম্ভাবনা",ascending=False).head(10)
st.write("**সম্ভাব্য Correct Scores (শীর্ষ ১০)**")
st.dataframe(score_df.assign(সম্ভাবনা=score_df["সম্ভাবনা"].map(lambda x:f"{x:.2%}")),use_container_width=True,hide_index=True)

st.subheader("৩. Asian Handicap Calculator")
side=st.selectbox("দল নির্বাচন", [home,away])
line=st.selectbox("Handicap line",[-2.0,-1.75,-1.5,-1.25,-1.0,-0.75,-0.5,-0.25,0.0,0.25,0.5,0.75,1.0,1.25,1.5,1.75,2.0],index=7)
odds=st.number_input("Bookmaker Decimal Odds",min_value=1.01,max_value=100.0,value=1.95,step=0.01)
# Asian line split into two adjacent quarter/half lines
def split_line(x):
    # quarter lines split into nearest half lines; others remain one
    q=round(x*4)
    if q%2:
        return [(math.floor(q/2)/2,0.5),(math.ceil(q/2)/2,0.5)]
    return [(x,1.0)]
def outcome_for_diff(diff, handicap):
    z=diff+handicap
    if z>1e-9: return "W"
    if z<-1e-9: return "L"
    return "P"
def ah_probs(team,line):
    outcomes={"FW":0.0,"HW":0.0,"P":0.0,"HL":0.0,"FL":0.0}
    parts=split_line(line)
    for i in range(max_goals+1):
      for j in range(max_goals+1):
        prob=matrix[i][j]
        diff=(i-j) if team==home else (j-i)
        states=[]
        for h,w in parts:
            r=outcome_for_diff(diff,h)
            states.append((r,w))
        # weighted average payoff unit fractions
        win=sum(w for r,w in states if r=="W")
        loss=sum(w for r,w in states if r=="L")
        push=sum(w for r,w in states if r=="P")
        if win==1: outcomes["FW"]+=prob
        elif loss==1: outcomes["FL"]+=prob
        elif push==1: outcomes["P"]+=prob
        elif win>0 and loss==0: outcomes["HW"]+=prob
        elif loss>0 and win==0: outcomes["HL"]+=prob
        else:
            # quarter line: half win + half loss; classify for transparency
            outcomes["HW"]+=prob*win
            outcomes["HL"]+=prob*loss
            outcomes["P"]+=prob*push
    return outcomes
ah=ah_probs(side,line)
ev=ah["FW"]*(odds-1)+ah["HW"]*(odds-1)/2-ah["FL"]-ah["HL"]/2
st.write(f"**{side} {line:+g}**")
a,b,c,d,e=st.columns(5)
a.metric("Full Win",f"{ah['FW']:.1%}")
b.metric("Half Win",f"{ah['HW']:.1%}")
c.metric("Push",f"{ah['P']:.1%}")
d.metric("Half Loss",f"{ah['HL']:.1%}")
e.metric("Full Loss",f"{ah['FL']:.1%}")
st.metric("Expected Value (per 1 unit stake)",f"{ev:+.2%}")
st.caption("EV হলো মডেল-নির্ভর অনুমান; মডেলের ভুল, অসম্পূর্ণ ডেটা ও বাজারের মার্জিন ফল বদলাতে পারে।")

st.subheader("৪. Odds & Fair Odds")
market=st.selectbox("1X2 Market",["Home Win","Draw","Away Win","Over 2.5","BTTS Yes"])
prob={"Home Win":p_home,"Draw":p_draw,"Away Win":p_away,"Over 2.5":p_over25,"BTTS Yes":p_btts}[market]
fair=1/prob if prob>0 else float("inf")
book_odds=st.number_input("এই মার্কেটের Bookmaker Odds",min_value=1.01,max_value=100.0,value=2.00,step=0.01,key="market_odds")
simple_ev=prob*book_odds-1
x,y,z=st.columns(3)
x.metric("Model Probability",f"{prob:.2%}")
y.metric("Fair Odds (no margin)",f"{fair:.2f}")
z.metric("Simple EV",f"{simple_ev:+.2%}")
st.caption("1X2/Over/BTTS-এর জন্য সাধারণ EV; Asian Handicap-এর জন্য উপরের settlement-aware EV ব্যবহার করুন।")

st.subheader("৫. Score Probability Heatmap")
heat=pd.DataFrame(matrix,index=[f"{home} {i}" for i in range(max_goals+1)],columns=[f"{away} {j}" for j in range(max_goals+1)])
fig=px.imshow(heat,labels=dict(x=away,y=home,color="Probability"),aspect="auto",text_auto=".1%")
st.plotly_chart(fig,use_container_width=True)

st.subheader("৬. API থেকে Fixture দেখা (ঐচ্ছিক)")
st.write("API-Football v3 key দিলে নির্দিষ্ট তারিখের fixtures দেখাতে পারবেন।")
fixture_date=st.date_input("Fixture Date",value=date.today())
if st.button("Fixtures আনুন"):
    if not api_key:
        st.warning("আগে Sidebar-এ API Key দিন, অথবা Manual Analysis ব্যবহার করুন।")
    else:
        try:
            r=requests.get("https://v3.football.api-sports.io/fixtures",params={"date":str(fixture_date)},headers={"x-apisports-key":api_key},timeout=20)
            r.raise_for_status()
            data=r.json().get("response",[])
            if data:
                rows=[]
                for item in data:
                    rows.append({"League":item["league"]["name"],"Home":item["teams"]["home"]["name"],"Away":item["teams"]["away"]["name"],"Kickoff":item["fixture"]["date"],"Fixture ID":item["fixture"]["id"]})
                st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
            else:
                st.info("এই তারিখে API থেকে fixture পাওয়া যায়নি।")
        except Exception as ex:
            st.error(f"API request failed: {ex}")

st.divider()
st.caption("সতর্কতা: এই টুলটি শিক্ষামূলক বিশ্লেষণ ও গবেষণার জন্য। এটি নিশ্চিত ফলাফল বা লাভের নিশ্চয়তা দেয় না। Model λ নিজে যাচাই করে দিন; API-র লাইসেন্স ও ব্যবহারের শর্ত মানুন।")
