#!/usr/bin/env python3
import html as H,json,os,sys
from datetime import date
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));import taxlib as T
HERE=Path(__file__).resolve().parent;CFG=T.CONFIG;TPL=(HERE/"page_template.html").read_text();PRESETS=(HERE/"presets.html").read_text();DEFAULT_FY=CFG["default_fy"];BASE=os.environ.get("SITE_BASE_URL",CFG["base_url"]).rstrip("/")
SOURCES="\n".join(f'<li><a href="{H.escape(s["url"])}" rel="noopener" target="_blank">{H.escape(s["label"])}</a></li>' for s in CFG["sources"])

def page_fy(meta):
  fy=meta.get("fy") or DEFAULT_FY
  return fy if fy in CFG["years"] else DEFAULT_FY

def page_days(meta):
  return int(meta.get("days") or CFG["default_days"])

def compare_inputs(meta):
  fy,days=page_fy(meta),page_days(meta)
  gst,help_=bool(meta.get("gst_inclusive")),bool(meta.get("has_help"))
  compare_from=meta.get("compare_from") or "salary"
  salary_includes_super=bool(meta.get("salary_includes_super"))
  contractor_mode="hourly" if compare_from=="hourly" or meta.get("contractor_unit")=="hourly" else "day"
  salary=float(meta.get("salary") or meta.get("amount") or 120000)
  rate=meta.get("rate")
  if compare_from!="salary" and rate is None:
    rate=meta.get("amount")
  if compare_from!="salary":
    salary=T.solve_payg_salary_for_contractor(rate,days,0,fy,help_,gst,meta.get("hours"),contractor_mode,salary_includes_super)
  elif rate is None:
    rate=T.solve_breakeven_contractor_day_rate(salary,days,0,fy,help_,salary_includes_super)
  return salary,rate,compare_from,salary_includes_super,contractor_mode,fy,days,gst,help_

def baked_compare(meta):
  salary,rate,compare_from,salary_includes_super,contractor_mode,fy,days,gst,help_=compare_inputs(meta)
  return T.compare_payg_contractor(salary,rate,days,0,fy,help_,salary_includes_super,gst,meta.get("hours"),contractor_mode,0,False)

def baked_result(meta):
  mode=meta["mode"];fy,days=page_fy(meta),page_days(meta)
  gst,help_=bool(meta.get("gst_inclusive")),bool(meta.get("has_help"))
  if mode=="compare":
    cmp=baked_compare(meta)
    return cmp["contractor"],cmp
  amount=int(meta["amount"])
  if mode=="target":
    solved=T.solve_day_rate_for_weekly_take_home(amount,days,0,fy,help_)
    return T.calculate("day",solved,days,False,0,fy,help_),solved
  return T.calculate(mode,amount,days,gst,0,fy,help_),None

def compare_answer(cmp,fy):
  salary_label=f"{T.money(cmp['enteredSalary'])} package including 12% super" if cmp["salaryIncludesSuper"] else f"{T.money(cmp['enteredSalary'])} base salary"
  return f"A {salary_label} is worth about {T.fmt_aud(cmp['paygBenefit'])} a year in take-home plus employer super in FY{fy}. The break-even contractor day rate is {T.fmt_aud2(cmp['breakevenDayEx'])} ex GST ({T.fmt_aud2(cmp['breakevenDayInc'])} inc GST) over {int(cmp['days'])} billable days. At the entered contractor rate, take-home after a 12% super set-aside is {T.fmt_aud(cmp['contractorNet'])}, a difference of {T.fmt_aud(cmp['netDifference'])} versus PAYG."

def answer(mode,amount,r,fy,days,solved=None,gst=False,help_=False):
  if mode=="compare":
    return compare_answer(solved,fy)
  if mode=="employee":
    eq=T.solve_contractor_day_rate_for_employee_salary(amount,days,0,fy,help_)
    return f"A {T.money(amount)} employee salary leaves an estimated {T.fmt_aud(r['takeHome'])} after resident income tax and Medicare in FY{fy}. Employer super is {T.fmt_aud(r['employerSuper'])} on top. A contractor would need about {T.fmt_aud(eq)}/day ex GST over {days} days for the same take-home."
  if mode=="target":
    help_bit=" with HELP/HECS repayments" if help_ else ""
    return f"A target take-home of {T.money(amount)} per week needs about {T.fmt_aud(solved)}/day ex GST over {days} billable days{help_bit} in FY{fy}. Estimated annual take-home is {T.fmt_aud(r['takeHome'])}."
  unit="hour" if mode=="hourly" else "day" if mode=="day" else "year"
  gst_bit=" GST inclusive" if gst else ""
  help_bit=f" HELP/HECS repayment is {T.fmt_aud(r['helpRepayment'])}," if help_ else ""
  return f"At {T.money(amount)} per {unit}{gst_bit}, estimated GST-exclusive revenue is {T.fmt_aud(r['annualEx'])} over {days} days. Resident income tax is {T.fmt_aud(r['tax'])}, Medicare is {T.fmt_aud(r['medicare'])},{help_bit} and take-home is about {T.fmt_aud(r['takeHome'])} ({T.fmt_aud(r['weeklyTakeHome'])}/week) in FY{fy}."

def faqs(mode,fy,days):
  other="FY2025-26" if fy!="2025-26" else "FY2026-27"
  items=[("Which financial year does this use?",f"Baked figures use FY{fy}. Use the financial-year switch to compare {other}."),("How is take-home calculated?",f"GST-exclusive revenue minus deductions, resident income tax, Medicare and an optional HELP repayment. This page uses {days} billable days."),("Does this include super?","For contractors, 12% is shown as a voluntary set-aside. For employees, 12% employer super is shown on top of salary."),("Is this tax advice?","No. It is an estimate for planning. Confirm your circumstances with the ATO or a registered tax agent.")]
  if mode!="employee":
    items.insert(2,("How is GST handled?","Taxable income uses GST-exclusive revenue. GST collected is treated as money remitted through BAS, not as take-home pay. Under $75,000 turnover, GST registration is optional."))
  items.insert(3,("How do HELP/HECS repayments work?",f"Tick the HELP/HECS box to subtract the FY{fy} marginal repayment. FY2025-26 starts at $67,000; FY2026-27 starts at $69,528. Repayment income here is taxable income only."))
  items.insert(4,("Why 220 billable days?","220 days is a planning default: about 260 weekdays minus leave, public holidays, sick days and non-billable time. Change the days field to match your workload."))
  if mode=="compare":
    items.insert(1,("How is the break-even contractor day rate calculated?","The solver finds the GST-exclusive day rate whose contractor take-home after tax, Medicare, optional HELP and a 12% super set-aside matches PAYG take-home plus 12% employer super, using the selected billable days and business expenses."))
    items.insert(2,("Can I enter a package that already includes super?","Yes. Choose package including 12% super and the calculator converts it to a base salary before tax and employer super are applied."))
  return items

def neighbours(mode,amount,fy,days,gst,help_):
  if fy!=DEFAULT_FY or days!=CFG["default_days"] or gst or help_ or mode=="target": return ""
  if mode=="day": items,path,label=T.PRESET_DAY_RATES,"/{v}-day-rate/",lambda v:f"{T.money(v)}/day"
  elif mode=="employee": items,path,label=T.PRESET_SALARIES,"/{v}-salary-after-tax/",lambda v:f"{T.money(v)} salary"
  elif mode=="hourly": items,path,label=T.PRESET_HOURLY_RATES,"/{v}-hourly-rate/",lambda v:f"{T.money(v)}/hour"
  else:return""
  if amount not in items:return""
  i=items.index(amount);rows=[]
  for v in items[max(0,i-2):i+3]:
    rr=T.calculate(mode,v,days,False,0,fy);current=v==amount;name=H.escape(label(v)) if current else f'<a href="{path.format(v=v)}">{H.escape(label(v))}</a>';cls=' class="current"' if current else '';aria=' aria-current="page"' if current else '';rows.append(f'<tr{cls}><th scope="row"{aria}>{name}</th><td>{T.fmt_aud(rr["annualEx"])}</td><td>{T.fmt_aud(rr["takeHome"])}</td></tr>')
  return f'<div class="table-scroll"><table class="baked neighbours"><caption>Nearby FY{fy} presets</caption><thead><tr><th scope="col">Preset</th><th scope="col">Annual</th><th scope="col">Take-home</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>'

def amount_label(mode):
  return {"employee":"Employee salary (AUD)","hourly":"Hourly rate (AUD)","target":"Target weekly take-home (AUD)","annual":"Annual contractor revenue (AUD)","compare":"PAYG salary (AUD)"}.get(mode,"Day rate (AUD)")

def gst_hint(mode, compare_from="salary"):
  if mode=="employee": return "Employee salaries do not include GST."
  if mode=="target": return "Target mode is solved ex GST."
  if mode=="compare" and compare_from=="salary": return "Break-even is solved ex GST. Switch to a contractor starting point to enter a GST-inclusive rate."
  if mode=="compare": return "Choose whether the contractor rate includes GST."
  return "Choose whether the entered amount includes GST."

def compare_placeholders(cmp):
  emp,con=cmp["employee"],cmp["contractor"]
  return {
    "__V_BREAKEVEN_EX__":T.fmt_aud2(cmp["breakevenDayEx"])+" /day ex GST",
    "__V_BREAKEVEN_INC__":T.fmt_aud2(cmp["breakevenDayInc"]),
    "__V_CMP_PAYG_GROSS__":T.fmt_aud(cmp["baseSalary"]),
    "__V_CMP_CON_GROSS__":T.fmt_aud(con["annualEx"]),
    "__V_CMP_PAYG_SUPER__":T.fmt_aud(emp["employerSuper"]),
    "__V_CMP_CON_SUPER__":T.fmt_aud(con["superSetAside"]),
    "__V_CMP_PAYG_DED__":T.fmt_aud(emp["deductions"]),
    "__V_CMP_CON_DED__":T.fmt_aud(con["deductions"]),
    "__V_CMP_PAYG_TAX__":T.fmt_aud(emp["tax"]),
    "__V_CMP_CON_TAX__":T.fmt_aud(con["tax"]),
    "__V_CMP_PAYG_MED__":T.fmt_aud(emp["medicare"]),
    "__V_CMP_CON_MED__":T.fmt_aud(con["medicare"]),
    "__V_CMP_PAYG_HELP__":T.fmt_aud(emp["helpRepayment"]),
    "__V_CMP_CON_HELP__":T.fmt_aud(con["helpRepayment"]),
    "__V_CMP_PAYG_TAKE__":T.fmt_aud(emp["takeHome"]),
    "__V_CMP_CON_TAKE__":T.fmt_aud(con["takeHome"]),
    "__V_CMP_PAYG_MONTH__":T.fmt_aud(cmp["paygTakeHomeMonthly"]),
    "__V_CMP_CON_MONTH__":T.fmt_aud(cmp["contractorTakeHomeMonthly"]),
    "__V_CMP_PAYG_WEEK__":T.fmt_aud(cmp["paygTakeHomeWeekly"]),
    "__V_CMP_CON_WEEK__":T.fmt_aud(cmp["contractorTakeHomeWeekly"]),
    "__V_CMP_PAYG_CASH__":T.fmt_aud(cmp["paygCashAfterSuper"]),
    "__V_CMP_CON_CASH__":T.fmt_aud(cmp["contractorCashAfterSuper"]),
    "__V_CMP_PAYG_BENEFIT__":T.fmt_aud(cmp["paygTotalPackage"]),
    "__V_CMP_CON_BENEFIT__":T.fmt_aud(cmp["contractorTotalPackage"]),
    "__V_CMP_DIFF__":T.fmt_aud(cmp["netDifference"]),
    "__COMPARE_SUMMARY__":H.escape(compare_answer(cmp,cmp["fy"])),
  }

def main():
  meta=json.loads(Path(sys.argv[1]).read_text());mode=meta["mode"]
  fy,days=page_fy(meta),page_days(meta);gst,help_=bool(meta.get("gst_inclusive")),bool(meta.get("has_help"));yc=CFG["years"][fy]
  compare_from=meta.get("compare_from") or "salary"
  salary_type="package" if meta.get("salary_includes_super") else "base"
  contractor_unit="hourly" if compare_from=="hourly" or meta.get("contractor_unit")=="hourly" else "day"
  if mode=="compare":
    salary,rate,compare_from,_,_,_,_,_,_=compare_inputs(meta)
    amount=int(round(float(meta.get("amount") or salary)))
  else:
    amount=int(meta["amount"]);salary=float(meta.get("salary") or 120000);rate=float(meta.get("rate") or 800)
  r,solved=baked_result(meta);faq=faqs(mode,fy,days);page_url=BASE+meta["path"]
  cmp=solved if mode=="compare" else T.compare_payg_contractor(120000,800,days,0,fy,False)
  person={"@type":"Person","@id":BASE+"/#author","name":CFG["author"]["name"],"url":CFG["author"]["url"],"sameAs":CFG["author"]["same_as"]};org={"@type":"Organization","@id":BASE+"/#publisher","name":CFG["publisher"]["name"],"url":CFG["publisher"]["url"],"sameAs":CFG["publisher"]["same_as"]}
  app={"@type":"WebApplication","@id":BASE+"/#calculator","name":CFG["site_name"],"url":page_url,"description":meta["desc"],"inLanguage":"en-AU","applicationCategory":"FinanceApplication","operatingSystem":"Any","dateModified":date.today().isoformat(),"author":{"@id":person["@id"]},"publisher":{"@id":org["@id"]},"offers":{"@type":"Offer","price":"0","priceCurrency":"AUD"}}
  faq_schema={"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}}for q,a in faq]}
  home=meta["path"]=="/"
  crumbs=[{"@type":"ListItem","position":1,"name":"Calculator","item":BASE+"/"}]
  if not home:
    crumbs.append({"@type":"ListItem","position":2,"name":"Presets","item":BASE+"/presets/"})
    crumbs.append({"@type":"ListItem","position":3,"name":meta["h1"],"item":page_url})
  breadcrumb={"@type":"BreadcrumbList","itemListElement":crumbs}
  ld={"@context":"https://schema.org","@graph":[person,org,app,faq_schema,breadcrumb]}
  cap=f"Preset snapshot, FY{fy}. Interactive results update when inputs change.";a=answer(mode,amount,r,fy,days,solved,gst,help_)
  crumb='' if home else f'<nav class="breadcrumbs no-print" aria-label="Breadcrumb"><ol><li><a href="/">Calculator</a></li><li><a href="/presets/">Presets</a></li><li aria-current="page">{H.escape(meta["h1"])}</li></ol></nav>'
  hero='<a class="primary no-print" href="#amount" id="hero-cta">Enter your rate</a>' if home else '<a class="ghost" href="/">Full calculator</a>'
  nxt='' if not home else '<section class="card next-step no-print" id="next-step"><h2>Next step</h2><p>Print this estimate, compare baked presets, or join the contractor tips list.</p><p class="cta-row"><button type="button" class="primary" id="next-print">Print / save PDF</button> <a class="ghost" href="/presets/">Browse presets</a> <a class="ghost" href="#lead-form">Get tips</a></p></section>'
  help_row=f'<tr><th scope="row">HELP/HECS repayment</th><td>{T.fmt_aud(r["helpRepayment"])}</td></tr>' if help_ else ""
  super_label="Employer super on top" if mode=="employee" else "Super set-aside (12%)"
  related=meta.get("related_html") or ""
  neighbour_mode="day" if mode=="compare" else mode
  neighbour_amount=int(round(r["dayEx"])) if mode=="compare" else amount
  repl={"__HELP_ROW__":help_row,"__SUPER_ROW_LABEL__":super_label,"__BREADCRUMB__":crumb,"__HERO_CTA__":hero,"__NEXT_STEP__":nxt,"__OG_TITLE__":H.escape(meta["title"]),"__OG_DESC__":H.escape(meta["desc"]),"__CANONICAL__":H.escape(page_url),"__OG_IMAGE__":H.escape(BASE+"/og.png"),"__FAQ_JSON_LD__":json.dumps(ld,ensure_ascii=False),"__ANALYTICS_DOMAIN__":H.escape(CFG["analytics_domain"]),"__PRESET_MODE__":mode,"__PRESET_AMOUNT__":str(amount),"__PRESET_GST__":"inc" if gst else "ex","__PRESET_HELP__":"1" if help_ else "0","__HELP_CHECKED__":" checked" if help_ else "","__FY__":fy,"__H1__":H.escape(meta["h1"]),"__INTRO__":H.escape(meta["intro"]),"__ANSWER_HEADING__":"Quick answer (example)" if meta.get("example") else "Quick answer","__ANSWER__":H.escape(a),"__AMOUNT_LABEL__":amount_label(mode),"__GST_HINT__":gst_hint(mode,compare_from),"__DAYS__":str(days),"__V_ANNUAL_EX__":T.fmt_aud(r["annualEx"]),"__V_ANNUAL_INC__":T.fmt_aud(r["annualIncl"]),"__V_GST__":T.fmt_aud(r["annualGst"]),"__V_DAY_EX__":T.fmt_aud2(r["dayEx"]),"__V_DAY_INC__":T.fmt_aud2(r["dayIncl"]),"__V_WEEKLY__":T.fmt_aud(r["weeklyGrossEx"]),"__V_TAX__":T.fmt_aud(r["tax"]),"__V_MEDICARE__":T.fmt_aud(r["medicare"]),"__V_EFF__":T.fmt_pct(r["effectiveRate"]),"__V_TAKE__":T.fmt_aud(r["takeHome"]),"__V_TAKE_WEEK__":T.fmt_aud(r["weeklyTakeHome"]),"__V_SUPER__":T.fmt_aud(r["employerSuper"] if mode=="employee" else r["superSetAside"]),"__V_TAKE_SUPER__":T.fmt_aud(r["takeHomeAfterSuper"]),"__SG_PCT__":str(int(CFG["sg_rate"]*100)),"__CAPTION__":cap,"__NEIGHBOURS__":neighbours(neighbour_mode,neighbour_amount,fy,days,gst,help_)+related,"__PRESETS__":PRESETS,"__FAQ_ITEMS__":"".join(f'<li><h3>{H.escape(q)}</h3><p>{H.escape(x)}</p></li>'for q,x in faq),"__SOURCES__":SOURCES,"__LAST_CHECKED__":yc["last_checked"],"__DATE_MODIFIED__":date.today().isoformat(),"__MEDICARE_NOTE__":H.escape(yc["medicare_note"]),"__PRESET_SALARY__":f"{float(salary):.2f}","__PRESET_RATE__":f"{float(rate):.2f}","__PRESET_SALARY_TYPE__":salary_type,"__PRESET_COMPARE_FROM__":compare_from,"__PRESET_CONTRACTOR_UNIT__":contractor_unit}
  repl.update(compare_placeholders(cmp))
  out=TPL
  for k,v in repl.items():out=out.replace(k,v)
  gst_value="inc" if gst else "ex"
  if mode=="hourly" or (mode=="compare" and contractor_unit=="hourly"): out=out.replace('<div id="hours-field" hidden>','<div id="hours-field">',1)
  if mode=="compare":
    out=out.replace('<div id="single-fields">','<div id="single-fields" hidden>',1)
    out=out.replace('<div id="compare-fields" hidden>','<div id="compare-fields">',1)
    out=out.replace('Deductions / year (AUD, optional)','Contractor business expenses / year (AUD, optional)',1)
    out=out.replace('<section class="card results-card" id="compare-results" hidden>','<section class="card results-card" id="compare-results">',1)
    out=out.replace('<section class="card results-card" id="single-results">','<section class="card results-card" id="single-results" hidden>',1)
    out=out.replace('data-compare-from="salary" aria-pressed="true"','data-compare-from="salary" aria-pressed="false"',1)
    out=out.replace(f'data-compare-from="{compare_from}" aria-pressed="false"', f'data-compare-from="{compare_from}" aria-pressed="true"', 1)
    if salary_type=="package":
      out=out.replace('data-salary-type="base" aria-pressed="true"','data-salary-type="base" aria-pressed="false"',1)
      out=out.replace('data-salary-type="package" aria-pressed="false"','data-salary-type="package" aria-pressed="true"',1)
  out=out.replace(f'data-mode="{mode}" aria-pressed="false"', f'data-mode="{mode}" aria-pressed="true"', 1)
  out=out.replace(f'data-gst="{gst_value}" aria-pressed="false"', f'data-gst="{gst_value}" aria-pressed="true"', 1)
  out=out.replace(f'data-fy="{fy}" aria-pressed="false"', f'data-fy="{fy}" aria-pressed="true"', 1)
  dest=Path(meta["outfile"]);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(out);print("wrote",dest)
if __name__=="__main__":main()
