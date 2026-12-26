#!/usr/bin/env python3
import json, subprocess, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE)); import taxlib as T
EDGES=[0,1,18200,18201,28011,28012,35012,35013,45000,45001,67000,67001,69528,69529,125000,125001,129717,129718,135000,135001,190000,190001,10_000_000]
FIELDS=["annualEx","annualIncl","annualGst","taxable","tax","medicare","helpRepayment","totalTax","takeHome","weeklyTakeHome","effectiveRate","superSetAside","employerSuper","takeHomeAfterSuper"]
COMPARE_FIELDS=["breakevenDayEx","breakevenDayInc","breakevenHourlyEx","paygBenefit","contractorNet","paygCashAfterSuper","contractorCashAfterSuper","paygTotalPackage","contractorTotalPackage","netDifference","baseSalary","paygTakeHomeMonthly","contractorTakeHomeMonthly","paygBenefitWeekly","contractorNetWeekly"]
NESTED=["annualEx","taxable","tax","medicare","helpRepayment","takeHome","employerSuper","superSetAside","takeHomeAfterSuper"]

def cases():
  out=[]
  for fy in T.CONFIG["years"]:
    for days in (1,220,365,-10):
      for rate in T.PRESET_DAY_RATES:
        for inc in (False,True): out.append({"mode":"day","amount":rate,"days":days,"gstInclusive":inc,"fy":fy})
    for amount in T.PRESET_SALARIES+EDGES:
      for mode in ("annual","employee"):
        for help_value in (False,True): out.append({"mode":mode,"amount":amount,"days":220,"gstInclusive":False,"hasHelp":help_value,"fy":fy})
    for rate in T.PRESET_HOURLY_RATES: out.append({"mode":"hourly","amount":rate,"days":220,"hoursPerDay":8,"gstInclusive":False,"fy":fy})
    for target in (500,1000,1500,2424,3000,5000): out.append({"mode":"solve","amount":target,"days":220,"deductions":15000,"hasHelp":True,"fy":fy})
    for salary in (80000,120000,150000,180000,200000):
      for help_value in (False,True):
        for package in (False,True):
          entered=salary*(1+T.CONFIG["sg_rate"]) if package else salary
          out.append({"mode":"breakeven","amount":entered,"days":220,"deductions":0,"hasHelp":help_value,"fy":fy,"salaryIncludesSuper":package})
          out.append({"mode":"compare","salary":entered,"contractorAmount":800,"days":220,"deductions":0,"hasHelp":help_value,"fy":fy,"salaryIncludesSuper":package,"gstInclusive":False,"contractorMode":"day","useBreakevenRate":False})
      out.append({"mode":"breakeven","amount":salary,"days":180,"deductions":12000,"hasHelp":True,"fy":fy,"salaryIncludesSuper":False})
      out.append({"mode":"compare","salary":salary,"days":220,"deductions":8000,"hasHelp":False,"fy":fy,"salaryIncludesSuper":False,"useBreakevenRate":True})
    for rate in (800,1000):
      out.append({"mode":"payg_equiv","amount":rate,"days":220,"deductions":0,"hasHelp":False,"fy":fy,"gstInclusive":False,"contractorMode":"day"})
      out.append({"mode":"payg_equiv","amount":rate/8,"days":220,"hoursPerDay":8,"deductions":5000,"hasHelp":True,"fy":fy,"gstInclusive":False,"contractorMode":"hourly"})
      out.append({"mode":"compare","salary":120000,"contractorAmount":rate,"days":220,"deductions":0,"hasHelp":False,"fy":fy,"gstInclusive":False,"contractorMode":"day"})
      out.append({"mode":"compare","salary":150000,"contractorAmount":rate*(1+T.CONFIG["gst_rate"]),"days":240,"deductions":10000,"hasHelp":True,"fy":fy,"gstInclusive":True,"contractorMode":"day"})
  return out

def main():
  cs=cases(); proc=subprocess.run(["node",str(HERE/"calc_runner.js")],input=json.dumps(cs),capture_output=True,text=True)
  if proc.returncode: print(proc.stderr); return 1
  js=json.loads(proc.stdout); bad=0
  for c,j in zip(cs,js):
    if c["mode"]=="solve":
      p=T.solve_day_rate_for_weekly_take_home(c["amount"],c["days"],c.get("deductions",0),c["fy"],c.get("hasHelp",False))
      if abs(j["solved"]-p)>.01: bad+=1; print("MISMATCH",c,"solved",j["solved"],p)
      continue
    if c["mode"]=="breakeven":
      p=T.solve_breakeven_contractor_day_rate(c["amount"],c["days"],c.get("deductions",0),c["fy"],c.get("hasHelp",False),c.get("salaryIncludesSuper",False),c.get("employeeDeductions",0))
      if abs(j["solved"]-p)>.01: bad+=1; print("MISMATCH",c,"solved",j["solved"],p)
      continue
    if c["mode"]=="payg_equiv":
      p=T.solve_payg_salary_for_contractor(c["amount"],c["days"],c.get("deductions",0),c["fy"],c.get("hasHelp",False),c.get("gstInclusive",False),c.get("hoursPerDay"),c.get("contractorMode","day"),c.get("salaryIncludesSuper",False),c.get("employeeDeductions",0))
      if abs(j["solved"]-p)>.01: bad+=1; print("MISMATCH",c,"solved",j["solved"],p)
      continue
    if c["mode"]=="compare":
      p=T.compare_payg_contractor(c["salary"],c.get("contractorAmount"),c.get("days"),c.get("deductions",0),c["fy"],c.get("hasHelp",False),c.get("salaryIncludesSuper",False),c.get("gstInclusive",False),c.get("hoursPerDay"),c.get("contractorMode","day"),c.get("employeeDeductions",0),c.get("useBreakevenRate",False))
      for f in COMPARE_FIELDS:
        if abs(j[f]-p[f])>.01: bad+=1; print("MISMATCH",c,f,j[f],p[f])
      for side in ("employee","contractor"):
        for f in NESTED:
          if abs(j[side][f]-p[side][f])>.01: bad+=1; print("MISMATCH",c,side,f,j[side][f],p[side][f])
      continue
    p=T.calculate(c["mode"],c["amount"],c.get("days"),c.get("gstInclusive",False),c.get("deductions",0),c["fy"],c.get("hasHelp",False),c.get("hoursPerDay"))
    for f in FIELDS:
      if abs(j[f]-p[f])>.01: bad+=1; print("MISMATCH",c,f,j[f],p[f])
  print(f"parity: {len(cs)} cases x tax/compare fields, {bad} mismatches")
  return bool(bad)
if __name__=="__main__": sys.exit(main())
