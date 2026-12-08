from pathlib import Path
from html import escape
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data'
st.set_page_config(page_title='Work–Life Balance Explorer',page_icon='◈',layout='wide',initial_sidebar_state='expanded')
st.markdown('''<style>
:root {--ink:#18374a;--teal:#167c80} .block-container{max-width:1280px;padding-top:2rem;padding-bottom:3rem} [data-testid="stMetric"]{border:1px solid #d7e2e7;border-radius:14px;padding:1rem;background:rgba(127,157,171,.04)} [data-testid="stMetricLabel"]{font-weight:600} .hero{background:linear-gradient(115deg,#16354b,#235a65);color:#fff;padding:1.7rem 2rem;border-radius:17px;margin-bottom:1rem}.hero h1{font-size:2rem;line-height:1.25;margin:.4rem 0;color:#fff} .hero p{color:#d5e9ed;margin:.65rem 0;line-height:1.65}.eyebrow{font-size:.74rem;letter-spacing:.15em;font-weight:700;color:#b8e1dd}.note{border-left:3px solid #2f8582;padding:.6rem 1rem;background:rgba(47,133,130,.08);margin:.8rem 0}.small{font-size:.85rem;color:#64748b} h2{letter-spacing:-.03em} div[data-testid="stSidebar"]{border-right:1px solid #d7e2e7}
[data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] p, [data-testid="stCaptionContainer"], [data-testid="stMetricLabel"], .hero, .note, h1,h2,h3,label{word-break:keep-all;overflow-wrap:normal;line-break:strict} [data-testid="stMetricValue"]{white-space:nowrap;font-size:clamp(1.25rem,2.2vw,2rem)} [data-testid="stMetricLabel"] p{white-space:normal} [data-testid="stMetric"]{min-width:0}
[data-testid="stMarkdownContainer"] p, [data-testid="stCaptionContainer"] p, .note{line-height:1.65;word-break:keep-all;overflow-wrap:break-word} .note{padding:.85rem 1rem} .eyebrow{letter-spacing:.03em} .readable-table{overflow-x:auto;margin:.6rem 0 1rem}.readable-table table{width:100%;border-collapse:collapse;font-size:.93rem;line-height:1.6}.readable-table th,.readable-table td{padding:.65rem .7rem;border-bottom:1px solid #d7e2e7;text-align:left;vertical-align:middle;word-break:keep-all;overflow-wrap:break-word}.readable-table th{background:#eaf3f4;color:#18374a}.readable-table td{min-width:4.8rem}
</style>''',unsafe_allow_html=True)
@st.cache_data
def j(name): return json.loads((DATA/name).read_text(encoding='utf-8'))
@st.cache_data
def c(name): return pd.read_csv(DATA/name)
S=j('summary.json'); SC=j('scenarios.json'); OBS=j('observed.json')
A={1:'회사 결정',2:'지정 시간 중 선택',3:'제한 내 직접 결정',4:'자유롭게 결정'}
W={'all':'전체','low':'낮음 (≤2점)','mid':'중간 (>2~4점)','high':'높음 (>4점)'}
H={'all':'전체','under35':'35시간 미만','35to40':'35~40시간 미만','40to50':'40~50시간 미만','over50':'50시간 이상'}
R=['매우 적당','적당','적당하지 않음','전혀 적당하지 않음']; COLORS=['#187d83','#86bab4','#e2b16b','#bc6e5c']
MODELS={'M1':'M1 · 자율성','M2':'M2 · 개인·직무 특성','M3':'M3 · 업무강도 추가','M4':'M4 · 상호작용 (주모형)','M4_hours_sample':'M4 · 근로시간 유효 표본','M5':'M5 · 근로시간 추가'}
SOURCE='산업안전보건연구원, 2023년 제7차 근로환경조사'
REFS=[('Kelly, E. L., & Moen, P. (2007). Rethinking the clockwork of work: Why schedule control may pay off at work and at home. Advances in Developing Human Resources, 9(4), 487–506.','https://doi.org/10.1177/1523422307305489','https://pmc.ncbi.nlm.nih.gov/articles/PMC4295783/','무료 전문'),('Kelly, E. L., Moen, P., & Tranby, E. (2011). Changing workplaces to reduce work-family conflict: Schedule control in a white-collar organization. American Sociological Review, 76(2), 265–290.','https://doi.org/10.1177/0003122411400056','https://pmc.ncbi.nlm.nih.gov/articles/PMC3094103/','무료 전문'),('Bakker, A. B., & Demerouti, E. (2007). The job demands-resources model: State of the art. Journal of Managerial Psychology, 22(3), 309–328.','https://doi.org/10.1108/02683940710733115','https://peopleful.io/Job-Demands-Resource-Model-research.pdf#page=2','합본 PDF 2–21쪽 (학술지 309–328쪽)'),('ten Brummelhuis, L. L., & Bakker, A. B. (2012). A resource perspective on the work-home interface: The work-home resources model. American Psychologist, 67(7), 545–556.','https://doi.org/10.1037/a0027974','https://www.isonderhouden.nl/doc/pdf/arnoldbakker/articles/articles_arnold_bakker_286.pdf','무료 원문 PDF'),('Badawy, P. J., & Schieman, S. (2021). Controlling or channeling demands? How schedule control influences the link between job pressure and the work-family interface. Work and Occupations, 48(3), 320–352.','https://doi.org/10.1177/0730888420965650','https://www.researchgate.net/publication/344330087','ResearchGate 전문')]

def pct(x):return f'{x*100:.2f}%'
def pp(x):return f'{100*x:+.2f}%p'
def ci(x):return f'{100*x["low"]:+.2f} ~ {100*x["high"]:+.2f}%p'
def pval(p):return '<.001' if p<.001 else f'{p:.4f}'
def chart(fig):
 fig.update_layout(template='plotly_white',font=dict(family='Arial, Malgun Gothic, sans-serif',size=13),margin=dict(l=10,r=15,t=24,b=12),legend_title_text='',height=340)
 st.plotly_chart(fig,use_container_width=True,config={'displayModeBar':False})
def hero(k,t,body):st.markdown(f'<div class="hero"><div class="eyebrow">{k}</div><h1>{t}</h1><p>{body}</p></div>',unsafe_allow_html=True)
def note(t):st.markdown(f'<div class="note">{t}</div>',unsafe_allow_html=True)
def heading(t,desc):st.header(t);st.caption(desc)
def table(df):
 if all(pd.api.types.is_object_dtype(dtype) or pd.api.types.is_string_dtype(dtype) for dtype in df.dtypes):
  head=''.join(f'<th>{escape(str(x))}</th>' for x in df.columns)
  rows=''.join('<tr>'+''.join(f'<td>{escape(str(x))}</td>' for x in row)+'</tr>' for row in df.itertuples(index=False,name=None))
  st.markdown(f'<div class="readable-table"><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>',unsafe_allow_html=True)
 else: st.dataframe(df,hide_index=True,use_container_width=True)
def pdisplay(row):return f'{pct(row["estimate"])} (95% CI {pct(row["low"])}–{pct(row["high"])})'

def autonomy_chart():
 d=c('descriptive_autonomy.csv').assign(자율성=lambda x:x.A.map(A),긍정응답률=lambda x:x.weighted_positive*100)
 f=px.bar(d,x='자율성',y='긍정응답률',text=d.긍정응답률.map(lambda v:f'{v:.2f}%'),color_discrete_sequence=['#367a8d'],hover_data={'N':True,'긍정응답률':':.2f'})
 f.update_traces(textposition='outside',cliponaxis=False);f.update_yaxes(range=[0,100],ticksuffix='%',title=None);f.update_xaxes(title=None);chart(f)
 st.caption('임금근로자 중 자율성 및 워라밸 유효 응답 29,681명 · 가중 비율 · 조정 전')

with st.sidebar:
 st.markdown('### WLB / Explorer')
 st.caption('피플 애널리틱스 연구')
 page=st.radio('메뉴',['01 연구 요약','02 이론과 연구모형','03 데이터 탐색','04 통계분석','05 시나리오 비교','06 HR 의사결정','07 연구방법·윤리'],label_visibility='collapsed')
 st.divider();st.caption('공개 연구용 실데이터 기반 / 개인 단위 자료 미포함')
 st.markdown('[공식 조사자료](https://www.data.go.kr/data/15119761/fileData.do)')

if page.startswith('01'):
 hero('01 연구 요약','유연근무 확대, 그것만으로 충분한가?','근무시간 자율성과 일·생활 균형의 관계 분석 — 업무강도의 조절효과를 중심으로')
 st.markdown('**핵심 결론:** 근무시간 자율성의 긍정적 관계는 뚜렷하지 않았다. 실제 근로시간과 업무강도에 대한 점검을 유연근무제 검토와 병행할 필요가 있다.')
 m=st.columns(4);m[0].metric('핵심 분석 표본',f'{S["core_N"]:,}명');m[1].metric('긍정 응답률 (유효 응답)',pct(S['weighted_positive_employee_valid_Y']));m[2].metric('업무강도 2→4점',pp(S['additional_checks']['M3_W_high_vs_low']['estimate']));m[3].metric('근로시간 40→50시간',pp(S['additional_checks']['M5_hours_50_vs_40']['estimate']))
 st.caption('긍정 응답률은 워라밸 문항에 응답한 임금근로자 기준이다. 확률 차이는 서로 다른 모형과 조건을 비교한 값으로, 정책 효과나 변수의 영향력 순위를 뜻하지 않는다.')
 a,b=st.columns([1.55,1]);
 with a: st.subheader('자율성별 워라밸');autonomy_chart()
 with b:
  st.subheader('가설 검증 요약')
  for h,t,res,p in [('H1','자율성','미지지',S['M3_autonomy_joint']['p']),('H2','업무강도','지지',S['M3_W']['p']),('H3','조절효과','주모형 미지지',S['interaction_M4']['p']),('H4','간접경로','제한적 지지',S['mediation']['indirect_component']['p'])]:
   st.markdown(f'**{h} · {t}**　{res}');st.caption(f'p {pval(p)}' if p<.001 else f'p = {pval(p)}')
 st.subheader('웹앱 사용 안내')
 st.markdown('왼쪽 메뉴의 **02 이론과 연구모형**에서 가설을 확인한다. **03 데이터 탐색**에서는 자율성·업무강도·주당 근로시간을 선택해 실제 응답 분포와 표본 수를 확인한다. **04 통계분석**에서는 회귀모형과 세 가지 분석 탭을 살펴본다. **05 시나리오 비교**에서는 기준과 비교 조건을 각각 선택해 추정확률의 차이를 확인한다. **06 HR 의사결정**과 **07 연구방법·윤리**에서 실무 제안, 분석 방법과 출처를 확인한다.')
 note('관찰자료의 관계를 확인한 연구다. 유연근무제의 실제 도입 효과는 기업 내부 시범 운영과 후속 평가로 확인해야 한다.')
elif page.startswith('02'):
 heading('이론과 연구모형','실무질문 → 이론 → 가설 → 분석을 연결한다.')
 st.markdown('**실무질문:** 워라밸 개선을 위해 유연근무 확대를 검토하는 HR 부서는 자율성 확대와 업무강도·근로시간 관리 중 무엇을 함께 고려해야 하는가?')
 l,r=st.columns(2)
 with l:
  st.markdown('#### 직무요구-자원 모형 (JD-R)');st.write('업무강도는 시간·에너지를 소모하는 직무요구, 근무시간 자율성은 일정 조정을 가능하게 하는 직무자원으로 해석한다. 자원이 요구의 부담을 완충할 가능성도 있다. (Bakker & Demerouti, 2007)')
 with r:
  st.markdown('#### 일과 가정의 자원 모형 (W-HR)');st.write('업무 부담이 개인자원을 소모하고 가정생활과 연결되는 경로를 설명한다. 개인시간 중 업무 수행은 이론적 경로의 관측 가능한 후보로 활용한다. (ten Brummelhuis & Bakker, 2012)')
 st.markdown('Kelly와 Moen(2007), Kelly 등(2011)의 연구는 일정 통제와 일·가정 관계의 근거를 제공한다. Badawy & Schieman(2021)은 업무압박과 일·생활 경계 모호화의 관계가 일정 통제 수준에 따라 달라질 수 있음을 보여준다. 기존 연구의 종속변수는 본 조사 문항과 동일하지 않다.')
 st.graphviz_chart('''digraph {rankdir=LR; node [shape=box,style="rounded,filled",fillcolor="#e7f2f1",fontname="Arial"]; X [label="근무시간 자율성 (X)"]; Y [label="일·생활 균형 (Y)"]; W [label="업무강도 (W)"]; I [label="X × W",fillcolor="#fff1d8"]; X -> Y [label="H1 (+)"]; W -> Y [label="H2 (-)"]; X -> I [style=dashed]; W -> I [style=dashed]; I -> Y [label="H3"]; }''')
 st.graphviz_chart('''digraph {rankdir=LR; node [shape=box,style="rounded,filled",fillcolor="#e7f2f1"]; W [label="업무강도"]; M [label="개인 자유시간 중 업무 수행"]; Y [label="워라밸"]; W -> M [label="+"]; M -> Y [label="-"]; W -> Y [label="직접 경로",style=dashed]; }''')
 table(pd.DataFrame([['H1','자율성 높은 범주에서 긍정적 관계'],['H2','업무강도와 워라밸의 부정적 관계'],['H3','업무강도가 높을수록 자율성의 긍정적 관계 약화'],['H4','업무강도 → 자유시간 중 업무 수행 → 워라밸의 탐색적 간접경로']],columns=['가설','내용']))
 note('조절효과는 관계가 달라지는 조건, 매개경로는 관계를 설명하는 중간 과정이다. 화살표는 이론적 가설이지 확인된 인과 방향이 아니다.')
elif page.startswith('03'):
 heading('데이터 탐색','주모형에 필요한 문항에 모두 응답한 28,441명의 가중 응답 분포를 확인한다. 아래 세 가지 조건을 선택하면 표본 수와 응답률이 바뀐다.')
 a,w,h=st.columns(3)
 with a: aa=st.selectbox('근무시간 자율성',['all','1','2','3','4'],format_func=lambda x:'전체' if x=='all' else A[int(x)])
 with w: ww=st.selectbox('업무강도',list(W),format_func=W.get)
 with h: hh=st.selectbox('주당 실제 근로시간',list(H),format_func=H.get)
 row=next(x for x in OBS if (x['A'],x['W'],x['H'])==(aa,ww,hh))
 if row['N'] is None:st.warning('해당 조건의 표본이 30명 미만이므로 결과를 표시하지 않습니다.')
 else:
  m=st.columns(3);m[0].metric('비가중 표본 수',f'{row["N"]:,}명');m[1].metric('가중 긍정 응답',pct(sum(row['shares'][:2])));m[2].metric('가중 부정 응답',pct(sum(row['shares'][2:])))
  f=go.Figure(go.Bar(x=R,y=[v*100 for v in row['shares']],marker_color=COLORS,text=[pct(v) for v in row['shares']],textposition='outside',cliponaxis=False));f.update_yaxes(range=[0,100],ticksuffix='%');chart(f)
  st.caption('조건별 단순 기술통계. 근로시간을 선택하면 해당 변수의 유효 응답만 포함. 표본수는 비가중, 비율은 가중값.')
 st.subheader('전체 자율성별 비교');autonomy_chart()
elif page.startswith('04'):
 heading('통계분석','긍정·부정으로 구분한 워라밸 응답을 분석하고, 조사 가중치와 표본설계를 반영한 95% 신뢰구간을 제시한다.')
 st.markdown('**모형 읽는 방법:** M1은 자율성만, M2는 개인·직무 특성, M3은 업무강도, M4는 자율성과 업무강도의 상호작용을 추가한다. M5는 실제 근로시간까지 고려한다. 근로시간 추가 전후 비교에는 동일한 유효 표본을 사용한다.')
 t1,t2,t3=st.tabs(['회귀분석','조절효과·민감도','탐색적 간접경로'])
 with t1:
  model=st.selectbox('회귀모형',list(MODELS),index=2,format_func=MODELS.get)
  allcoef=c('model_coefficients.csv');d=allcoef[allcoef.model==model].copy();key=d[d.term.str.startswith('C(A)')|d.term.isin(['Wc','hours10'])].copy()
  def name(x):
   for k,v in A.items():
    if f'T.{k}.0]' in x:return v+(' × 업무강도' if ':Wc' in x else ' vs 회사 결정')
   return {'Wc':'업무강도 1점 증가','hours10':'주당 10시간 증가'}.get(x,x)
  key['항목']=key.term.map(name);f=go.Figure(go.Scatter(x=key.OR,y=key['항목'],mode='markers',marker=dict(color='#187d83',size=9),error_x=dict(type='data',array=key.CI_high-key.OR,arrayminus=key.OR-key.CI_low)));f.add_vline(x=1,line_dash='dash',line_color='#718096');f.update_xaxes(title='오즈비 (OR)');f.update_yaxes(autorange='reversed');chart(f)
  table(key.assign(p=key.p.map(pval))[['항목','OR','CI_low','CI_high','p','N']].round(4).rename(columns={'CI_low':'95% CI 하한','CI_high':'95% CI 상한'}))
  st.caption('오즈비(OR)는 긍정 응답 확률을 부정 응답 확률로 나눈 값의 비율을 비교한다. OR가 1보다 작으면 긍정 응답 오즈가 낮은 방향이다. 95% 신뢰구간(CI)은 추정의 불확실성을 나타내며 p값이 0.05 미만이면 통계적으로 유의하다고 판단한다.')
  st.caption('자율성의 비교 기준은 회사 결정이며, 상호작용 모형에서는 업무강도 3점에서 자율성의 관계를 비교한다.')
  with st.expander('전체 회귀계수 및 모형 진단'):
   table(d.round(5));st.write(f'최대 VIF {S["max_VIF"]:.2f} (주모형). 모든 모형 수렴. AUC는 학습표본 내 수치로 예측 성능 검증이 아님.');st.json(S['model_metrics'])
 with t2:
  st.markdown(f'**주모형 상호작용 전체 검정:** p = {S["interaction_M4"]["p"]:.4f} — 방향성 가설 미지지')
  d=c('interaction_probabilities.csv');f=go.Figure()
  for i,col in zip([2,3,4],['#187d83','#567da8','#c18843']):
   z=d[d.W==i];f.add_trace(go.Scatter(x=z.A.map(A),y=z.estimate*100,mode='lines+markers',name=f'업무강도 {i}점',line=dict(color=col),error_y=dict(type='data',array=(z.high-z.estimate)*100,arrayminus=(z.estimate-z.low)*100)))
  f.update_yaxes(ticksuffix='%',title='조정 추정확률',range=[65,92]);chart(f);st.caption('M4에서 동일한 표본 특성을 유지해 조건별 평균 긍정 응답 확률과 95% 신뢰구간을 계산했다. 세로축 65–92%로 확대. 분석 표본 28,441명.')
  rows=[('주모형',S['interaction_M4']['p']),('근로시간 포함',S['interaction_M5']['p']),('업무강도 범주형',S['additional_checks']['flexible_workload_interaction']['p'])]; smap={'unweighted':'가중치 미적용','speed':'작업속도 단독','deadline':'마감압박 단독','very_suitable':'매우 적당만 긍정','not_very_unsuitable':'전혀 부적당만 부정'};rows += [(smap[r.model],r.p) for r in c('sensitivity.csv').itertuples()];table(pd.DataFrame([(x,pval(y),'유의' if y<.05 else '비유의') for x,y in rows],columns=['조건','p','검정']))
  note('업무강도 또는 긍정 응답의 기준을 바꾸면 일부 유의한 결과가 나타났지만 방향이 일관되지 않았다. 업무강도가 높을수록 자율성의 이점이 약해진다는 가설을 안정적으로 확인하지 못했다.')
 with t3:
  m=S['mediation'];d=m['indirect_component'];cols=st.columns(3);cols[0].metric('업무강도 2점 · 자유시간 업무',pct(m['M_prevalence_low']));cols[1].metric('업무강도 4점 · 자유시간 업무',pct(m['M_prevalence_high']));cols[2].metric('간접경로 확률 차이',f'{100*d["estimate"]:+.3f}%p');st.write(f'95% CI {100*d["low"]:+.3f} ~ {100*d["high"]:+.3f}%p; p={d["p"]:.4f}; N={m["N"]:,}')
  st.write('한 달에 여러 번 이상 자유시간에 업무를 수행한 경우를 1로 정의했다. 업무강도가 높을수록 자유시간 업무 확률이 높았지만, 이 경로를 통한 워라밸 확률 차이는 매우 작았다. 근로시간을 추가로 고려하면 자유시간 업무와 워라밸의 관계도 불명확했다(p=.190). 구조방정식이 아닌 탐색적 경로 분석이며 인과관계를 입증하지 않는다.')
elif page.startswith('05'):
 heading('근로조건 시나리오 비교','M5의 실제 분석 결과를 이용해 동일한 표본 특성에서 두 근로조건의 평균 긍정 응답 확률을 비교한다. 분석 표본 27,521명.')
 def scenario(col,label,key,defaults):
  with col:
   st.subheader(label);a=st.selectbox('자율성',list(A),index=defaults[0]-1,format_func=A.get,key=key+'a');w=st.selectbox('업무강도',[2,3,4],index=defaults[1]-2,key=key+'w');h=st.selectbox('주당 실제 근로시간',[40,50],index=int(defaults[2]==50),key=key+'h');k=f'{a}-{w}-{h}';row=SC['points'][k];st.metric('긍정 응답 추정확률',pct(row['estimate']));st.caption(f'95% CI {pct(row["low"])} ~ {pct(row["high"])}');st.caption('유사 관측 표본: '+(f'{row["near_N"]:,}명' if row['near_N'] is not None else '30명 미만 (주의)'));return k
 ca,cb=st.columns(2);ka=scenario(ca,'기준 조건','a',(1,3,50));kb=scenario(cb,'비교 조건','b',(2,2,40));d=SC['contrasts'][ka+'|'+kb];st.metric('비교 − 기준',pp(d['estimate']));st.caption(f'차이의 95% 신뢰구간 {ci(d)} (두 추정치의 공분산 반영)');note('기준과 비교 조건에서 각각 자율성, 업무강도, 주당 근로시간을 선택한다. 총 24개 조합을 실제 회귀모형(M5)으로 계산했다. 유사 관측 표본은 자율성이 같고 업무강도 ±0.5점, 근로시간 ±5시간인 응답자 수로, 비교 조건의 자료가 얼마나 있는지 보여준다. 확률 차이는 모형상의 비교이며 정책 시행의 실제 효과나 개인의 워라밸 판정이 아니다.')
elif page.startswith('06'):
 heading('HR 의사결정 지원','결과에 따라 검토할 조치와 후속 검증 계획')
 table(pd.DataFrame([['1','실제 근로시간','연장근무·근무시간 실태 점검','40→50시간 대비 -8.03%p','근로시간·워라밸·업무성과'],['2','업무강도','업무량·작업속도·마감 일정 점검','2→4점 대비 -2.02%p','업무강도·마감 준수·워라밸'],['3','유연근무 확대','직무별 시범 운영 후 확대 여부 판단','자율성 전체 검정 p=.3363','제도 이용률·워라밸·생산성'],['4','자유시간 보호','퇴근 후 업무 수행/연락 실태 추가 조사','간접경로 작고 강건성 제한','자유시간 업무 수행 빈도']],columns=['검토순서','대상','실행 제안','근거','후속 측정']))
 st.markdown('#### 실행 주체 및 결정 규칙')
 st.write('HR은 현업 리더와 함께 근로시간 및 업무강도를 점검하고, 유연근무 시범 운영 전후에 같은 지표를 반복 측정한다. 가능하면 비교 부서를 포함한다. 워라밸 개선과 근로시간·업무강도 악화 여부, 업무성과 및 운영 비용을 함께 검토해 확대·수정·보류를 결정한다. 예시 기준: 긍정 응답률 5%p 이상 개선, 근로시간·업무강도 증가 없음, 성과·비용 기준 충족 시 확대 검토. 일부 지표 악화 시 수정 후 재평가, 결과가 불명확하면 보류한다. 5%p는 연구의 추정 정책효과가 아닌 예시이며, 실제 기준은 기업이 사전에 정한다.')
 note('검토순서는 분석 결과와 실행 가능성을 반영한 제안이지 인과적 효과나 효과크기의 순위가 아니다. 개인 성과평가·감시·불이익에 사용하지 않는다.')
else:
 heading('연구방법 · 윤리 · 참고문헌','분석 재현성 및 출처 확인')
 st.markdown('#### 자료 및 전처리');st.write(f'전체 {S["raw_records"]:,}명 중 임금근로자 {S["employees"]:,}명. 주모형 유효 표본 {S["core_N"]:,}명, 근로시간 추가 {S["hours_N"]:,}명, 매개경로 {S["med_N"]:,}명. 원자료의 형식 오류 비임금근로자 1행을 제외하고 별도 파서로 교차 검증했다.')
 table(pd.DataFrame([['X','wtime_arr1','4범주, 회사 결정 기준'],['Y','wbalance','1·2 긍정, 3·4 부정'],['W','winten2_1 / winten2_2','8−원점수 평균(1~7점)'],['M','wtime_ftwork','월 여러 번 이상=1'],['통제','age, gender, occ, comp_sizea_r','연령, 성별, 직종, 사업장 규모'],['추가','wtime_r','주당 실제 근로시간']],columns=['역할','변수명','처리']))
 st.write(f'모집단 특성을 반영하기 위해 wt3 가중치를 적용했다. 55개 층과 5,007개 조사구의 표본설계를 반영해 신뢰구간과 p값을 계산했다(Taylor 선형화, t/F 검정). 업무강도 두 문항의 신뢰도 α={S["alpha"]:.3f}로, 점수를 합쳐 하나의 지표로 사용했다. 필요한 문항에 모두 응답한 사람을 분석하고 근로시간은 별도 모형에 추가했다. 응답 기준별 관계가 동일하다는 가정(비례오즈 검정, p<.001)이 충족되지 않아 긍정 응답 기준을 변경해 결과를 비교했다.')
 st.markdown('#### 한계 및 AI 활용');st.write('한 시점의 조사자료이므로 원인과 결과의 방향이나 조사에서 측정하지 않은 요인의 영향을 배제할 수 없다. 워라밸 문항은 근무시간이 개인생활에 적합한지를 측정하며, 근무시간 결정 방식은 실제 유연근무제 도입 여부와 다르다. 집계 결과만 제공하고 30명 미만의 표본은 표시하지 않는다. 연구자는 주제와 연구 방향을 결정하고 교수 피드백을 반영한 설계 및 산출물 검토와 수정 요청을 수행했다. ChatGPT를 활용해 문헌 검토, Python 분석·검증, 웹앱 및 설명서를 작성했다. 원자료 재분석과 결과표 비교를 완료했으며, 자세한 검증 근거는 아래 기록에서 확인할 수 있다.')
 st.markdown('#### 참고문헌');
 for r in REFS:st.markdown(f'{r[0]}  \n[DOI]({r[1]}) · [{r[3]}]({r[2]})')
 st.markdown('[산업안전보건연구원 (2023). 제7차 근로환경조사 원자료, 코드북, 조사표 및 자료이용설명서.](https://www.data.go.kr/data/15119761/fileData.do)')
 with st.expander('분석 기록 및 검증 근거'):
  st.code((ROOT/'verification.txt').read_text(encoding='utf-8'));st.download_button('분석 결과 요약 JSON', (DATA/'summary.json').read_bytes(),'summary.json','application/json');st.download_button('모형 계수 CSV',(DATA/'model_coefficients.csv').read_bytes(),'model_coefficients.csv','text/csv')
st.divider();st.caption(SOURCE+' · 연구용 집계 자료 / 개별 근로자 평가 금지')
