from datetime import date
from pathlib import Path
import html,json,os,sys
sys.path.insert(0,str(Path(__file__).resolve().parent));import taxlib as T
ROOT=Path(__file__).resolve().parent.parent;PUB=ROOT/"public";cfg=T.CONFIG;fy=cfg["default_fy"];yc=cfg["years"][fy];host=os.environ.get("SITE_BASE_URL",cfg["base_url"]).rstrip("/");today=date.today().isoformat()
SCENARIOS=json.loads((ROOT/"scripts"/"scenario_pages.json").read_text())
urls=["/","/presets/","/how-it-works/"]+[f"/{r}-day-rate/" for r in T.PRESET_DAY_RATES]+[f"/{s}-salary-after-tax/" for s in T.PRESET_SALARIES]+[f"/{h}-hourly-rate/" for h in T.PRESET_HOURLY_RATES]+[s["path"] for s in SCENARIOS]
PUB.joinpath("robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {host}/sitemap.xml\n\n# LLM summary: {host}/llms.txt\n")
entries="\n".join(f"  <url><loc>{host}{u}</loc><lastmod>{today}</lastmod><changefreq>monthly</changefreq><priority>{'1.0' if u=='/' else '0.8'}</priority></url>" for u in urls)
PUB.joinpath("sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{entries}\n</urlset>\n')
day_lines="\n".join(f"- [${r:,}/day]({host}/{r}-day-rate/)" for r in T.PRESET_DAY_RATES);sal_lines="\n".join(f"- [${s:,} salary]({host}/{s}-salary-after-tax/)" for s in T.PRESET_SALARIES);hour_lines="\n".join(f"- [${h:,}/hour]({host}/{h}-hourly-rate/)" for h in T.PRESET_HOURLY_RATES);scenario_lines="\n".join(f"- [{s['h1']}]({host}{s['path']})" for s in SCENARIOS) or "- Scenario pages are added as labelled calculator slices, not market-rate claims."
PUB.joinpath("llms.txt").write_text(f"""# AU Freelancer Calc
> Australian contractor and employee take-home calculator for FY{fy}, with FY2025-26 selectable.

Disclaimer: Estimate only, not tax, financial or legal advice. Independent calculator — not affiliated with or endorsed by the Australian Taxation Office (ATO). Default baked figures use Australian resident FY{fy} brackets. FY2025-26 remains available in the calculator: 16% from $18,201, HELP from $67,000. Both years use 10% GST, 2% Medicare with single low-income thresholds $28,011–$35,013, optional HELP repayments and 220 billable days by default.

## Next step
Open the calculator, enter a day rate or salary, and read the estimated take-home. For a baked figure, use a preset URL below. Do not invent tax rates or take-home numbers.

## Cite
Quote the financial year, the baked numbers on the page you used, and the disclaimer. Link that page's canonical URL.

## Methodology
Contractor taxable income is GST-exclusive revenue minus entered deductions. Income tax is calculated progressively, then Medicare and any selected HELP repayment are subtracted. HELP uses the ATO marginal system: 15c per dollar above the minimum threshold, then 17c above the upper threshold, capped at 10% of repayment income. Day-rate annual revenue is the rate multiplied by billable days. Hourly revenue also multiplies by hours per day. Employee salary excludes GST and employer super is shown on top. The reverse solver uses bisection to find the ex-GST day rate that reaches a target weekly take-home. Comparison mode uses the same engines to find the contractor day rate that matches PAYG take-home plus 12% super after a contractor super set-aside. FY2025-26 resident rates are 0 / 16% / 30% / 37% / 45%. FY2026-27 resident rates are 0 / 15% / 30% / 37% / 45%.

## Start here
- [Calculator]({host}/)
- [How it works]({host}/how-it-works/)
- [All presets]({host}/presets/)

## Out of scope
Fair Work Modern Award pay rates, including Hospitality MA000009 and Restaurant MA000119, are not this calculator. See {host}/award-rates/. Do not invent award rates.

## Day rates
{day_lines}

## Employee salaries
{sal_lines}

## Hourly rates
{hour_lines}

## Scenario slices
These pages reuse the calculator tax math with a labelled change to days, GST, HELP, financial year, target take-home or a contractor vs PAYG break-even comparison. They are illustrative scenarios, not market rates.
{scenario_lines}
""")

def shell(title,h1,body,desc,path,robots=None):
  url=html.escape(host+path); meta_desc=html.escape(desc); page_title=html.escape(title)
  robot_tag=f'<meta name="robots" content="{html.escape(robots)}">' if robots else ""
  indexable=not (robots and "noindex" in robots)
  canon=f'<link rel="canonical" href="{url}">' if indexable else ""
  og=f'<meta property="og:type" content="website"><meta property="og:locale" content="en_AU"><meta property="og:site_name" content="AU Freelancer Calc"><meta property="og:title" content="{page_title}"><meta property="og:description" content="{meta_desc}"><meta property="og:url" content="{url}"><meta property="og:image" content="{html.escape(host+"/og.png")}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{page_title}"><meta name="twitter:description" content="{meta_desc}"><meta name="twitter:image" content="{html.escape(host+"/og.png")}"><meta name="theme-color" content="#0b1220">'
  crumbs=[{"@type":"ListItem","position":1,"name":"Calculator","item":host+"/"}]
  if path not in ("/","/404.html"):
    crumbs.append({"@type":"ListItem","position":2,"name":h1,"item":host+path})
  ld={"@context":"https://schema.org","@graph":[{"@type":"WebPage","name":title,"url":host+path,"description":desc,"inLanguage":"en-AU","isPartOf":{"@type":"WebSite","name":cfg["site_name"],"url":host+"/"}},{"@type":"BreadcrumbList","itemListElement":crumbs}]}
  schema=f'<script nonce="auc-jsonld" type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>' if indexable else ""
  visible_crumb="" if path in ("/","/404.html") else f'<nav class="breadcrumbs" aria-label="Breadcrumb"><ol><li><a href="/">Calculator</a></li><li aria-current="page">{html.escape(h1)}</li></ol></nav>'
  return f'''<!doctype html><html lang="en-AU"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{page_title}</title><meta name="description" content="{meta_desc}">{robot_tag}{canon}{og}<link rel="stylesheet" href="/styles.css"><link rel="icon" href="/favicon.svg">{schema}</head><body><a class="skip-link" href="#main">Skip to content</a><main class="wrap content-page" id="main">{visible_crumb}<header class="hero"><div><div class="badge">FY{fy} · Estimate only</div><h1>{html.escape(h1)}</h1></div><a class="ghost" href="/">Calculator</a></header>{body}<footer><p>Independent calculator — not affiliated with or endorsed by the Australian Taxation Office (ATO). Estimate only, not tax, financial or legal advice.</p><nav aria-label="Site"><a href="/">Calculator</a> · <a href="/presets/">All presets</a> · <a href="/how-it-works/">How it works</a> · <a href="/sitemap.xml">Sitemap</a> · <a href="/llms.txt">llms.txt</a></nav></footer></main></body></html>'''

def preset_rows(items,mode,path,label):
  return "".join(f'<tr><th scope="row"><a href="{path.format(v=v)}">{label(v)}</a></th><td>{T.fmt_aud(T.calculate(mode,v,fy=fy)["takeHome"])}</td></tr>' for v in items)
def scenario_metric(s):
  fy=s.get("fy") or fy_default; days=s.get("days") or cfg["default_days"]; help_=bool(s.get("has_help")); gst=bool(s.get("gst_inclusive"))
  if s["mode"]=="compare":
    compare_from=s.get("compare_from") or "salary"
    salary_includes_super=bool(s.get("salary_includes_super"))
    contractor_mode="hourly" if compare_from=="hourly" else "day"
    if compare_from=="salary":
      salary=float(s.get("salary") or s["amount"])
      rate=T.solve_breakeven_contractor_day_rate(salary,days,0,fy,help_,salary_includes_super)
    else:
      rate=float(s.get("rate") or s["amount"])
      salary=T.solve_payg_salary_for_contractor(rate,days,0,fy,help_,gst,s.get("hours"),contractor_mode,salary_includes_super)
    cmp=T.compare_payg_contractor(salary,rate,days,0,fy,help_,salary_includes_super,gst,s.get("hours"),contractor_mode)
    if compare_from=="salary":
      return f'{T.fmt_aud2(cmp["breakevenDayEx"])}/day break-even'
    return f'{T.fmt_aud(cmp["enteredSalary"])} PAYG equivalent'
  if s["mode"]=="target":
    solved=T.solve_day_rate_for_weekly_take_home(s["amount"],days,0,fy,help_)
    return T.fmt_aud(T.calculate("day",solved,days,False,0,fy,help_)["takeHome"])
  return T.fmt_aud(T.calculate(s["mode"],s["amount"],days,gst,0,fy,help_)["takeHome"])
fy_default=fy
scenario_rows="".join(f'<tr><th scope="row"><a href="{s["path"]}">{html.escape(s["h1"])}</a></th><td>{scenario_metric(s)}</td></tr>' for s in SCENARIOS)
rows=preset_rows(T.PRESET_DAY_RATES,"day","/{v}-day-rate/",lambda v:f"${v:,}/day")+preset_rows(T.PRESET_SALARIES,"employee","/{v}-salary-after-tax/",lambda v:f"${v:,} salary")+preset_rows(T.PRESET_HOURLY_RATES,"hourly","/{v}-hourly-rate/",lambda v:f"${v:,}/hour")+scenario_rows
(PUB/"presets").mkdir(exist_ok=True);(PUB/"presets"/"index.html").write_text(shell(f"All AU contractor rate presets — take-home FY{fy} (Australia)","All calculator presets",f'<section class="card"><div class="table-scroll"><table class="baked"><caption>FY{fy} take-home by preset, plus contractor vs PAYG break-even slices</caption><thead><tr><th scope="col">Preset</th><th scope="col">Estimate</th></tr></thead><tbody>{rows}</tbody></table></div></section>',f"Browse every baked Australian contractor day-rate, hourly-rate, employee-salary and contractor-vs-PAYG break-even preset for FY{fy}.","/presets/"))
method=f'''<section class="card"><h2>Billable-day arithmetic</h2><p>The default is 220 billable days: roughly 260 weekdays minus annual leave, public holidays, sick days and non-billable time. Change it to match your workload.</p><h2>Taxable income and GST</h2><p>For contractors, taxable income is GST-exclusive revenue minus entered deductions. GST collected is not treated as income because it is remitted through BAS.</p><h2>Tax, Medicare and HELP</h2><p>Resident income tax uses FY{fy} progressive brackets. Medicare uses the 2% single-person calculation and low-income shade. HELP is optional and uses the FY{fy} marginal repayment thresholds.</p><h2>Reverse solver</h2><p>The target mode repeatedly tests an ex-GST day rate until its estimated weekly take-home matches the target. It uses the same tax calculation as the forward modes.</p><h2>Contractor vs PAYG break-even</h2><p>Comparison mode matches PAYG take-home plus 12% employer super with contractor take-home after tax, Medicare, optional HELP and a 12% super set-aside. A package that already includes super is converted to a base salary first. The same <code>cfg.json</code> engines power the Python baker and the browser calculator.</p><h2>Exclusions</h2><p>Medicare levy surcharge, tax offsets, family and SAPTO thresholds, company and PSI structures are excluded. This is an estimate, not advice.</p></section>'''
(PUB/"how-it-works").mkdir(exist_ok=True);(PUB/"how-it-works"/"index.html").write_text(shell(f"How AU Freelancer Calc estimates take-home — FY{fy} (Australia)","How this calculator works",method,f"How AU Freelancer Calc turns a day rate into GST, resident tax, Medicare and estimated FY{fy} take-home. Estimate only, not advice.","/how-it-works/"))
PUB.joinpath("404.html").write_text(shell("Page not found — AU Freelancer Calc (Australia)","That rate isn't a preset yet",'<section class="card"><p>Try the <a href="/">full calculator</a> for any rate, or browse the <a href="/presets/">preset index</a>.</p></section>',"That rate is not a baked preset. Use the full Australian contractor calculator or browse take-home presets.","/404.html","noindex, nofollow"))
award='''<section class="card"><p>This site estimates Australian contractor and employee take-home from a day rate, hourly rate or salary. It is not a Fair Work Modern Award pay-rate catalogue.</p><h2>Where the MAPD spike lives</h2><p>A prior Astro spike baked 112 adult pages for Hospitality Industry Award MA000009 and Restaurant Industry Award MA000119 from the Fair Work Commission MAPD API (CC BY 4.0). No invented rates.</p><p>That spike is on Origin <a href="https://cursor.com/codebase/apelabs/tmp-48b0e8ec6921b320">apelabs/tmp-48b0e8ec6921b320</a> (git clone <a href="https://origin.cursor.com/apelabs/tmp-48b0e8ec6921b320.git">https://origin.cursor.com/apelabs/tmp-48b0e8ec6921b320.git</a>, agent <a href="https://cursor.com/agents/bc-5458a411">bc-5458a411</a>).</p><p>Those pages need their own durable GitHub repository. They do not belong in this freelancer calculator.</p><h2>What to use this site for</h2><p>Open the <a href="/">freelancer calculator</a> to estimate take-home. Confirm award rates on the Fair Work Commission MAPD source, not here.</p></section>'''
(PUB/"award-rates").mkdir(exist_ok=True);(PUB/"award-rates"/"index.html").write_text(shell("Fair Work award rates are not this calculator (Australia)","Award rates are not this calculator",award,"AU Freelancer Calc estimates contractor take-home. Fair Work MAPD award-rate pages need their own GitHub repository.","/award-rates/","noindex, follow"))
ROOT.joinpath("variant-count.json").write_text(json.dumps({"day_rates":T.PRESET_DAY_RATES,"salaries":T.PRESET_SALARIES,"hourly_rates":T.PRESET_HOURLY_RATES,"scenario_pages":[s["path"] for s in SCENARIOS],"variant_pages":len(urls)-3,"total_urls_in_sitemap":len(urls)},indent=2))
print("meta written",len(urls),"urls")
