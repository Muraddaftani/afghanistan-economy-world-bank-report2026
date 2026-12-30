from __future__ import annotations

import base64
import csv
import io
import json
from dataclasses import asdict
from pathlib import Path

import altair as alt
import streamlit as st

from economy import DARI_SUMMARY, PRESETS, REPORT, Scenario, calculate

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="از آب تا نان · From Water to Bread", page_icon="🌾", layout="wide")
ss = st.session_state
if "inputs" not in ss:
    ss.inputs = asdict(Scenario())
    ss.revision = 0
    ss.scenario = "baseline"

with st.sidebar:
    language = st.selectbox("زبان / Language", ["دری", "English"], key="language")
dari = language == "دری"

def t(d: str, e: str) -> str:
    return d if dari else e

def num(value: float, digits: int = 1, signed: bool = False) -> str:
    if abs(value) < 0.5 * 10**(-digits):
        value = 0
    result = format(value, ("+" if signed and value > 0 else "") + f",.{digits}f")
    if "." in result:
        result = result.rstrip("0").rstrip(".")
    return result.translate(str.maketrans("0123456789.,", "۰۱۲۳۴۵۶۷۸۹٫٬")) if dari else result

def pct(value: float, signed: bool = True) -> str:
    return num(value, signed=signed) + t("٪", "%")

SCENARIOS = {
    "baseline": ("ارقام مبنای راپور", "Report baseline"),
    "work": ("یک روز کار بیشتر", "One extra workday"),
    "dry": ("۲۰٪ آب آبیاری کمتر", "20% less irrigation water"),
    "trade": ("دالر و انتقال گران‌تر", "Costlier dollar and freight"),
    "farm": ("خانوادهٔ گندم‌فروش", "Wheat-selling family"),
    "custom": ("سناریوی شما", "Your scenario"),
}
TOPICS = {
    "family": ("عاید خانواده", "Household"),
    "water": ("آب و زراعت", "Water & farming"),
    "production": ("تولید و نفوس", "GDP & population"),
    "trade": ("تجارت و افغانی", "Trade & currency"),
    "report": ("راپور و چشم‌انداز", "Report & outlook"),
}
# The canonical scenario is independent of the current language or visible widgets.
def apply_preset(which: str) -> None:
    ss.inputs = asdict(Scenario(**PRESETS[which]))
    ss.revision += 1
    ss.scenario = which

def save_input(field: str, widget: str) -> None:
    ss.inputs[field] = ss[widget]
    ss.scenario = "baseline" if ss.inputs == asdict(Scenario()) else "custom"

def control(field: str, labels: tuple[str, str], low, high, step, help_text=None):
    key = f"v-{language}-{ss.revision}-{field}"
    st.slider(t(*labels), low, high, ss.inputs[field], step, key=key,
              on_change=save_input, args=(field, key), help=t(*help_text) if help_text else None)

@st.cache_data
def art_uri():
    path = ROOT / "assets" / "valley.webp"
    if not path.exists():
        return ""
    return base64.b64encode(path.read_bytes()).decode("ascii")

direction = "rtl" if dari else "ltr"
shade = "270deg" if dari else "90deg"
art_position = "30%" if dari else "65%"
rtl_rules = """
[data-testid=stMain] :is(h1,h2,h3,p,li), [data-testid=stSidebar] :is(h1,h2,h3,p,li),
[data-testid=stMetric], [data-testid=stAlert] {direction:rtl;text-align:right}
""" if dari else ""
st.html(f"""<style>
.block-container{{padding-top:2.15rem;padding-bottom:2.5rem;max-width:1440px}}
[data-testid=stMetric]{{background:#fff;border:1px solid #d8e4d9;border-radius:12px;padding:10px 16px;height:100%}}
[data-testid=stMetricValue]{{color:#154c3e}}
.hero{{background:linear-gradient({shade},#0a3029 4%,#0b352ee8 32%,#153c3050 70%,#0b352e0a),url('data:image/webp;base64,{art_uri()}') {art_position} 52%/cover no-repeat;
border-radius:16px;min-height:205px;display:flex;align-items:center;padding:clamp(18px,3vw,40px);color:white;direction:{direction};margin-bottom:14px}}
.hero article{{max-width:530px}}.hero .issue{{font-size:.84rem;letter-spacing:.035em;font-weight:650;color:#f6dfab}}
.hero h1{{font-family:Georgia,Tahoma,serif;font-weight:bold;font-size:clamp(2.3rem,5vw,4.2rem);color:#fff;line-height:1.2;margin:8px 0;padding:0}}
.hero p{{font-size:1.02rem;margin:0;color:#f4f8ee;line-height:1.65}}
@media(max-width:700px){{.block-container{{padding:1.2rem .9rem}}.hero{{min-height:170px}}.hero article{{max-width:86%}}}}
{rtl_rules}</style>""")
st.html(f"""<section class="hero"><article><div class="issue">{t("افغانستان  /  نومبر ۲۰۲۶","AFGHANISTAN  /  NOVEMBER 2026")}</div>
<h1>{t("از آب تا نان","From water to bread")}</h1><p>{t("اقتصاد رشد کرد. چرا خانوادهٔ یک کارگر روزمزد آرد کمتری خریده توانست؟","The economy grew. Why could a casual worker’s family afford less flour?")}</p></article></section>""")

with st.sidebar:
    st.subheader(t("سناریو را انتخاب کنید", "Choose a scenario"))
    for code in ["work", "dry", "trade", "farm"]:
        st.button(t(*SCENARIOS[code]), use_container_width=True, key="preset-"+code,
                  on_click=apply_preset, args=(code,))
    st.button(t("بازگشت به ارقام راپور", "Reset to report"), key="reset", type="primary",
              on_click=apply_preset, args=("baseline",), use_container_width=True)
    st.divider()
    st.caption(t("منبع ارقام", "Source edition"))
    st.markdown(f"[{t('بانک جهانی · نومبر ۲۰۲۶', 'World Bank · November 2026')}]({REPORT})")
    st.caption(t("ارقام مبنا از همین نسخهٔ ثابت است. هر تغییر شما نتیجهٔ سناریو را همان لحظه محاسبه می‌کند.",
                 "The baseline is a fixed report edition. Moving a control recalculates the scenario immediately."))

s = Scenario(**ss.inputs)
m = calculate(s)
column1, column2, column3, column4 = st.columns(4)
column1.metric(t("رشد تولید داخلی", "Real GDP growth"), pct(m.gdp_growth_pct))
column2.metric(t("تولید به ازای هر نفر", "Output per person"), pct(m.gdp_per_person_pct),
               help=t("محاسبه از نرخ‌های گِردشده. برآورد راپور برای ۲۰۲۶ منفی ۳٫۳٪ است.",
                      "Calculated from rounded rates. The report’s FY2026 estimate is −3.3%."))
column3.metric(t("حاصل گندم · میلیون تُن", "Wheat harvest · million tonnes"), num(m.wheat_mt, 2))
column4.metric(t("آرد در هفته · کیلو", "Flour per week · kg"), num(m.flour_kg_week))

st.caption(t("سناریوی فعال", "Active scenario") + " · " + t(*SCENARIOS[ss.scenario]))
topic = st.radio(t("بخش مورد بررسی", "Explore a topic"), list(TOPICS),
                 format_func=lambda code: t(*TOPICS[code]), horizontal=True, key="topic",
                 label_visibility="collapsed")

def chart(labels, values, colors, unit, digits=1):
    """Horizontal bars with a common zero and directly labeled values."""
    records = [{"category": label, "value": round(value, 5), "color": color, "display": num(value,digits)}
               for label, value, color in zip(labels, values, colors)]
    high = max([1.0] + values) * 1.21
    data = alt.Chart(alt.Data(values=records)).encode(
        y=alt.Y("category:N", sort=labels, title=None, axis=alt.Axis(labelLimit=200, labelFontSize=13, ticks=False, domain=False)),
        x=alt.X("value:Q", title=unit, scale=alt.Scale(domain=[0, high]), axis=alt.Axis(tickCount=5, format="~s")),
        tooltip=[alt.Tooltip("category:N",title=t("ردیف","Series")), alt.Tooltip("value:Q",title=unit,format=f",.{digits}f")],
    )
    bars = data.mark_bar(size=21,cornerRadiusEnd=4).encode(color=alt.Color("color:N",scale=None,legend=None))
    labels_layer = data.mark_text(align="left",dx=6,color="#173d34",fontSize=13,fontWeight=600).encode(text="display:N")
    figure = (bars+labels_layer).properties(height=47*len(records)+16).configure_view(stroke=None)
    st.altair_chart(figure,use_container_width=True, theme=None)

def source(p: int):
    st.caption(f"[{t('منبع · صفحهٔ','Source · PDF page')} {num(p,0)}]({REPORT}#page={p})")

def source_text(d: str,e: str):
    st.caption(t(d,e))

def download_csv():
    target = io.StringIO()
    writer = csv.writer(target)
    writer.writerow(["edition", "scenario", "kind", "field", "baseline", "scenario_value"])
    for kind, baseline, selected in [("input", asdict(Scenario()), asdict(s)),
                                      ("output", asdict(calculate(Scenario())), asdict(m))]:
        for name, value in selected.items():
            writer.writerow(["World Bank ADU Nov 2026",ss.scenario,kind,name,round(baseline[name],6),round(value,6)])
    return target.getvalue().encode("utf-8-sig")

teal, gold, sage = "#23795f", "#bd8431", "#8da899"
kg, afn = t("کیلو", "kg"), t("افغانی", "AFN")

if topic != "report":
    controls, visual = st.columns([1,1.4],gap="large")

if topic == "family":
    with controls:
        st.subheader(t("کار و مزد خانواده", "Work and wages"))
        control("days",("روزهای کار در هفته","Workdays per worker per week"),0.0,7.0,0.01)
        control("wage",("مزد روزانه · افغانی","Daily wage · AFN"),0,1200,1)
        control("flour_base",("قیمت آغازین آرد · افغانی برای هر کیلو","Starting flour price · AFN per kg"),10.0,80.0,0.05,
                ("از تقسیم ۵۹۱ افغانی بر ۲۰ کیلو به دست آمده است.","Illustrative implied price from AFN 591 divided by 20 kg."))
        with st.expander(t("دیگر اعضا و عواید خانواده", "Other earners and farm sales")):
            control("earners",("تعداد کارگران روزمزد","Number of daily wage earners"),0,6,1)
            control("other_income",("دیگر عواید هفتگی · افغانی","Other weekly cash income · AFN"),0,5000,10)
            control("sales_kg",("فروش هفتگی گندم پیش از تغییر حاصل · کیلو","Weekly wheat sales before the shock · kg"),0,200,1)
            control("farm_price",("قیمت فرضی فروش گندم · افغانی برای هر کیلو","Assumed farm selling price · AFN per kg"),5,60,1)
    with visual:
        st.subheader(t("عاید یک هفته برای چند کیلو آرد می‌رسد؟","How much flour can a week’s income buy?"))
        chart([t("سپتمبر ۲۰۲۵","Sept 2025"),t("سپتمبر ۲۰۲۶","Sept 2026"),t("سناریوی خانواده","Family scenario")],
              [28,20,m.flour_kg_week],[sage,teal,gold],kg)
        st.write(t(f"عواید نقدی این خانواده در هفته {num(m.weekly_cash_afn)} افغانی است. با قیمت {num(m.flour_price_afn_kg,2)} افغانی برای هر کیلو، این پول برای {num(m.flour_kg_week)} کیلو آرد می‌رسد.",
                   f"Weekly cash receipts are {num(m.weekly_cash_afn)} AFN. At {num(m.flour_price_afn_kg,2)} AFN per kg, that buys {num(m.flour_kg_week)} kg of flour."))
        if s.sales_kg:
            st.caption(t("عواید ناخالص فروش گندم در هفته", "Weekly gross wheat-sale receipts")+" · "+num(m.wheat_receipts_afn_week)+" "+afn)
        source_text("رقم‌های سپتمبر اوسط کارگر روزمزد است. محاسبه فرض می‌کند تمام عاید صرف آرد شود. کرایه، مصارف کشت و دیگر هزینه‌ها جداست.",
                    "The September observations describe one average casual worker. Flour purchasing power assumes all receipts are available for flour. Rent, farm costs and other spending are outside this measure.")
        source(26)
elif topic == "water":
    with controls:
        st.subheader(t("آب گندم آبی","Water available to irrigated wheat"))
        control("water",("تغییر آب آبیاری نسبت به مبنا · ٪","Irrigation water change from baseline · %"),-50,50,1)
        control("water_response",("تغییر فرضی حاصل در برابر ۱٪ تغییر آب · ٪","Assumed yield change per 1% change in water · %"),0.0,1.0,0.05)
        with st.expander(t("اثر فرضی بر قیمت و اقتصاد","Price and GDP assumptions")):
            control("wheat_price_response",("افزایش قیمت آرد در برابر ۱٪ کاهش حاصل · ٪","Flour price rise per 1% fall in total wheat · %"),0.0,1.0,0.05)
            control("wheat_exposure",("سهم زراعت که مانند گندم تغییر می‌کند · ٪","Share of agriculture moving with wheat · %"),0,100,5)
    with visual:
        st.subheader(t("حاصل گندم در این سناریو","Wheat harvest in this scenario"))
        chart([t("گندم آبی","Irrigated"),t("گندم للمی","Rainfed"),t("مجموع گندم","Total wheat")],
              [m.irrigated_mt,0.63,m.wheat_mt],[teal,sage,gold],t("میلیون تُن","Million tonnes"),2)
        st.write(t(f"تغییر حاصل نسبت به مبنای ۲۰۲۶ برابر {pct(m.wheat_change_pct)} است. توان خرید هفتگی خانواده به {num(m.flour_kg_week)} کیلو آرد می‌رسد.",
                   f"The harvest changes by {pct(m.wheat_change_pct)} from 2026. The family can afford {num(m.flour_kg_week)} kg of flour per week."))
        source_text("راپور ۴٫۵۲ میلیون تُن گندم آبی و ۰٫۶۳ میلیون تُن گندم للمی را ثبت کرده است. اثر آب بر حاصل یک فرض قابل تنظیم است. مساحت کشت و باران ثابت اند.",
                    "The report records 4.52m tonnes irrigated and 0.63m rainfed. The water response is an editable assumption. Planted area and rainfall are held constant.")
        source(29)
elif topic == "production":
    with controls:
        st.subheader(t("تولید و رشد نفوس","Output and population growth"))
        control("growth",("رشد تولید پیش از تغییر آب · ٪","GDP growth before a water shock · %"),-10.0,15.0,0.1)
        control("population",("رشد سالانهٔ نفوس · ٪","Annual population growth · %"),0.0,15.0,0.1)
    with visual:
        st.subheader(t("آیا تولید با نفوس هم‌قدم است؟","Is output keeping up with population?"))
        chart([t("سال گذشته","Previous year"),t("تولید امسال","Total output"),t("نفوس امسال","Population"),t("تولید سرانه","Output per person")],
              [100,100+m.gdp_growth_pct,100+s.population,100+m.gdp_per_person_pct],[sage,teal,sage,gold],t("شاخص · سال گذشته = ۱۰۰","Index · previous year = 100"))
        st.write(t("تغییر تولید به ازای هر نفر در این سناریو","Change in output per person in this scenario")+" **"+pct(m.gdp_per_person_pct)+"**")
        source_text("بانک جهانی برای ۲۰۲۶ افت ۳٫۳٪ تولید سرانه را برآورد کرد. محاسبه از نرخ‌های گرد‌شدهٔ ۳٪ رشد تولید و ۶٫۶٪ رشد نفوس، افت ۳٫۴٪ را نشان می‌دهد. معاش خانواده را جداگانه در بخش کار و مزد تعیین کنید.",
                    "The report estimates a 3.3% fall per person in FY2026. Calculating from rounded growth rates of 3% and 6.6% gives a 3.4% fall. Family wages are set independently under Household.")
        source(17)
elif topic == "trade":
    with controls:
        st.subheader(t("افغانی و راه‌های تجارت","Currency and trade routes"))
        control("fx",("تغییر افغانی لازم برای یک دالر · ٪","Change in AFN needed for one dollar · %"),-30,50,1,
                ("عدد مثبت یعنی افغانی ضعیف‌تر شده است.","A positive value means a weaker afghani."))
        control("freight",("تغییر هزینهٔ واردات به اثر انتقال · ٪","Freight-related change in delivered import cost · %"),-30,60,1)
        control("exports",("صادرات سالانهٔ کالا و خدمات · میلیارد دالر","Annual goods and services exports · USD bn"),0.0,25.0,0.1)
        control("imports",("واردات سالانهٔ کالا و خدمات · میلیارد دالر","Annual goods and services imports · USD bn"),0.0,30.0,0.1)
        with st.expander(t("فرض انتقال هزینه به قیمت آرد","Import-cost pass-through")):
            control("import_share",("سهم فرضی قیمت آرد وابسته به واردات · ٪","Assumed import-cost exposure of flour price · %"),0,100,5)
    with visual:
        st.subheader(t("تراز تجارت سالانه","Annual trade balance"))
        balance=t("مازاد تجارت","Surplus") if m.trade_deficit_usd_bn<0 else t("کسری تجارت","Deficit")
        chart([t("صادرات","Exports"),t("واردات","Imports"),balance],[s.exports,s.imports,abs(m.trade_deficit_usd_bn)],[teal,sage,gold],t("میلیارد دالر","Billion USD"))
        st.write(t(f"تغییر هزینهٔ واردات به افغانی {pct(m.import_cost_change_pct)} است. قیمت آرد در این سناریو {num(m.flour_price_afn_kg,2)} افغانی برای هر کیلو می‌شود.",
                   f"The landed cost in AFN changes by {pct(m.import_cost_change_pct)}. The scenario flour price is {num(m.flour_price_afn_kg,2)} AFN/kg."))
        source_text("حدود ۹۷٪ واردات از مسیر ایران و آسیای میانه رسید. تغییر نرخ ارز و کرایه بر قیمت فرضی آرد اثر دارد. مبلغ صادرات و واردات، تراز تجارت را تعیین می‌کند.",
                    "Around 97% of imports arrived through Iran and Central Asia. Currency and freight drive the flour-price scenario. Trade totals determine the trade balance.")
        source(41)
else:
    st.subheader(t("رشد اقتصاد و تولید سرانه","The economy and output per person"))
    st.caption(t("ارقام این نمودار از راپور است. ۲۰۲۵ و ۲۰۲۶ برآورد، و ۲۰۲۷ و ۲۰۲۸ پیش‌بینی‌اند.",
                 "This chart uses the report figures. FY2025–26 are estimates and FY2027–28 are projections."))
    total_label, per_label = t("تولید داخلی","GDP"),t("تولید سرانه","GDP per person")
    records = []
    for year, total, per in [(2025,4.8,-5.6),(2026,3.0,-3.3),(2027,3.3,0.6),(2028,3.5,0.8)]:
        for series, rate in [(total_label,total),(per_label,per)]:
            records.append({"year":str(year),"series":series,"rate":rate})
    figure = alt.Chart(alt.Data(values=records)).mark_bar(cornerRadiusEnd=2).encode(
        x=alt.X("year:N",title=t("سال مالی","Fiscal year"),axis=alt.Axis(labelAngle=0)),
        xOffset="series:N", y=alt.Y("rate:Q",title=t("رشد سالانه · ٪","Annual growth · %")),
        color=alt.Color("series:N",scale=alt.Scale(domain=[total_label,per_label],range=[teal,gold]),
                        legend=alt.Legend(title=None,orient="bottom")),
        tooltip=[alt.Tooltip("year:N",title=t("سال","Year")), alt.Tooltip("series:N",title=t("شاخص","Indicator")),alt.Tooltip("rate:Q",title="%",format=".1f")],
    ).properties(height=280).configure_view(stroke=None)
    st.altair_chart(figure,use_container_width=True,theme=None)
    source(54)
    notes = json.loads((ROOT / "report_notes.json").read_text(encoding="utf-8"))
    for item in notes:
        with st.expander(t(*item["title"])):
            st.write(t(*item["text"]))
            source(item["page"])

with st.expander(t("این محاسبه‌ها چگونه کار می‌کنند؟", "How the calculations work")):
    st.markdown(t(
        """- **عواید هفتگی خانواده** از روزهای کار × مزد روزانه × شمار کارگران، به‌علاوهٔ دیگر عواید و عواید ناخالص فروش گندم به دست می‌آید. آن را بر قیمت آرد تقسیم کنید تا توان خرید به کیلو محاسبه شود. قیمت آغازین ۲۹٫۵۵ افغانی از ۵۹۱ افغانی و ۲۰ کیلو استنباط شده است.
- **آب و گندم** در سناریوی آغازین، ۱٪ تغییر آب حاصل گندم آبی را ۰٫۵٪ تغییر می‌دهد. گندم للمی ثابت است. ۱٪ کاهش در مجموع گندم، به فرض ۰٫۲۵٪ بر قیمت آرد می‌افزاید. فروش گندم یک خانواده به تناسب حاصل کل تغییر می‌کند.
- **تولید و نفوس** وزن تقریبی زراعت از سهم ۲٫۶ واحد فیصدی آن در رشد و رشد تقریباً ۸٪ زراعت گرفته شده است. فرض آغازین این است که ۲۵٪ زراعت با گندم تغییر می‌کند. شاخص تولید تقسیم بر شاخص نفوس، تولید به ازای هر نفر را می‌دهد.
- **افغانی و انتقال** تغییر هزینه‌های ارز و انتقال به‌صورت ضربی ترکیب می‌شود. ۵۰٪ قیمت آرد در آغاز از هزینهٔ واردات اثر می‌گیرد. می‌توانید همهٔ این حساسیت‌ها را تغییر دهید. این روابط برای آزمودن سناریوها انتخاب شده‌اند. پیش‌بینی بانک جهانی در بخش «راپور و چشم‌انداز» آمده است.""",
        """- **Weekly household cash** is workdays × daily wage × earners, plus other income and gross wheat-sale receipts. Divide by the flour price for affordable kilograms. The starting AFN 29.55/kg is inferred from AFN 591 and 20 kg.
- **Water and wheat.** The default assumption is a 0.5% irrigated-yield change per 1% water change. Rainfed wheat is fixed. A 1% fall in total wheat raises flour prices by an assumed 0.25%. The family’s wheat sale volume follows the total harvest.
- **Output and population.** Agriculture contributed 2.6 growth points at about 8% sector growth. This supplies an approximate GDP weight. An assumed 25% of agriculture tracks the wheat shock. Divide the output index by the population index to find output per person.
- **Currency and freight.** Exchange-rate and transport shocks compound. An assumed 50% of the retail flour price is exposed to landed import costs. The sensitivities are editable. The official forecasts appear under Report & outlook."""
    ))
st.divider()
links,export = st.columns([2,1])
with links:
    st.markdown(f"[{t('متن کامل راپور','Full World Bank report')}]({REPORT}) · [{t('خلاصهٔ دری','Dari summary')}]({DARI_SUMMARY})")
with export:
    st.download_button(t("دریافت ارقام این سناریو · CSV","Download this scenario · CSV"),
                       download_csv(),"afghanistan-scenario.csv","text/csv",on_click="ignore")
