(function(){
  const $=s=>document.querySelector(s), $$=s=>document.querySelectorAll(s), CFG=window.AU_CALC_CONFIG, F=window.AUCalc;
  window.plausible=window.plausible||function(){(window.plausible.q=window.plausible.q||[]).push(arguments)};
  const params=new URLSearchParams(location.search), isHome=/^\/(index\.html)?$/.test(location.pathname);
  let saved=null;try{saved=isHome?JSON.parse(localStorage.getItem('aucalc')||'null'):null}catch(e){}
  const preset={
    mode:document.body.dataset.presetMode||'day',
    amount:document.body.dataset.presetAmount||'800',
    gst:document.body.dataset.presetGst||'ex',
    fy:document.body.dataset.presetFy||CFG.default_fy,
    days:document.body.dataset.presetDays||CFG.default_days,
    help:document.body.dataset.presetHelp||'0',
    salary:document.body.dataset.presetSalary||'120000',
    rate:document.body.dataset.presetRate||'800',
    salaryType:document.body.dataset.presetSalaryType||'base',
    compareFrom:document.body.dataset.presetCompareFrom||'salary',
    contractorUnit:document.body.dataset.presetContractorUnit||'day'
  };
  const MODES=['day','annual','target','employee','hourly','compare'];
  let mode=params.get('mode')||(saved&&saved.mode)||preset.mode;
  if(!MODES.includes(mode))mode='day';
  let gstInclusive=(params.get('gst')||(saved&&saved.gst)||preset.gst)==='inc';
  let fy=params.get('fy')||(saved&&saved.fy)||preset.fy;
  if(!CFG.years[fy])fy=CFG.default_fy;
  let salaryType=params.get('salaryType')||(saved&&saved.salaryType)||preset.salaryType;
  if(salaryType!=='package')salaryType='base';
  let compareFrom=params.get('compareFrom')||(saved&&saved.compareFrom)||preset.compareFrom;
  if(!['salary','day','hourly'].includes(compareFrom))compareFrom='salary';
  const amount=$('#amount'),days=$('#days'),ded=$('#deductions'),hours=$('#hours'),help=$('#has-help'),amountLabel=$('#amount-label');
  const salary=$('#salary'),rate=$('#rate');
  let calcTimer, lastSingle=null, lastCompare=null;
  const bakedHeading=$('#answer-heading')?.textContent||'Quick answer';
  const bakedAnswer=$('#quick-answer')?.textContent||'';
  function track(name,props){window.plausible(name,{props:props||{}})}
  function setPressed(nodes,predicate){nodes.forEach(b=>{const on=predicate(b);b.classList.toggle('active',on);b.setAttribute('aria-pressed',String(on))})}
  function contractorUnit(){return compareFrom==='hourly'?'hourly':'day'}
  function updateControls(){
    setPressed($$('[data-mode]'),b=>b.dataset.mode===mode);
    setPressed($$('[data-gst]'),b=>(b.dataset.gst==='inc')===gstInclusive);
    setPressed($$('[data-fy]'),b=>b.dataset.fy===fy);
    setPressed($$('[data-salary-type]'),b=>b.dataset.salaryType===salaryType);
    setPressed($$('[data-compare-from]'),b=>b.dataset.compareFrom===compareFrom);
    const compare=mode==='compare';
    const gstLocked=mode==='target'||mode==='employee'||(compare&&compareFrom==='salary');
    const gstSeg=$('#gst-seg');gstSeg.setAttribute('aria-disabled',String(gstLocked));$$('[data-gst]').forEach(b=>b.disabled=gstLocked);
    $('#single-fields').hidden=compare;
    $('#compare-fields').hidden=!compare;
    $('#single-results').hidden=compare;
    $('#compare-results').hidden=!compare;
    $('#hours-field').hidden=!(mode==='hourly'||(compare&&compareFrom==='hourly'));
    amountLabel.textContent=mode==='day'?'Day rate (AUD)':mode==='annual'?'Annual contractor revenue (AUD)':mode==='target'?'Target weekly take-home (AUD)':mode==='employee'?'Employee salary (AUD)':'Hourly rate (AUD)';
    $('#gst-hint').textContent=mode==='target'?'Target mode is solved ex GST.':mode==='employee'?'Employee salaries do not include GST.':compare&&compareFrom==='salary'?'Break-even is solved ex GST. Switch to a contractor starting point to enter a GST-inclusive rate.':compare?'Choose whether the contractor rate includes GST.':'Choose whether the entered amount includes GST.';
    $('#deductions-label').textContent=compare?'Contractor business expenses / year (AUD, optional)':'Deductions / year (AUD, optional)';
    $('#salary-label').textContent=salaryType==='package'?'PAYG package incl. 12% super (AUD)':'PAYG base salary (AUD)';
    $('#rate-label').textContent=compareFrom==='hourly'?'Contractor hourly rate (AUD)':'Contractor day rate (AUD)';
    $('#badge-fy').textContent=fy;$$('.current-fy').forEach(el=>el.textContent=fy);
  }
  function currentDays(){let d=Number(days.value);if(!d)d=CFG.default_days;if(d<1)d=1;if(days.value!==''&&Number(days.value)!==d)days.value=String(d);return d}
  function sync(){
    const state={mode,gst:gstInclusive?'inc':'ex',fy,amount:amount.value,days:days.value,ded:ded.value,hours:hours.value,help:help.checked?'1':'0',salary:salary.value,rate:rate.value,salaryType,compareFrom};
    try{history.replaceState(null,'',location.pathname+'?'+new URLSearchParams(state));if(isHome)localStorage.setItem('aucalc',JSON.stringify(state))}catch(e){}
  }
  function changedFromBake(){
    if(mode==='compare'){
      return mode!==preset.mode||String(salary.value)!==String(preset.salary)||String(rate.value)!==String(preset.rate)||gstInclusive!==(preset.gst==='inc')||currentDays()!==Number(preset.days||CFG.default_days)||(Number(ded.value)||0)!==0||fy!==preset.fy||help.checked!==(preset.help==='1')||salaryType!==preset.salaryType||compareFrom!==preset.compareFrom;
    }
    return mode!==preset.mode||String(amount.value)!==String(preset.amount)||gstInclusive!==(preset.gst==='inc')||currentDays()!==Number(preset.days||CFG.default_days)||(Number(ded.value)||0)!==0||fy!==preset.fy||help.checked!==(preset.help==='1');
  }
  function updateBaked(r){
    const changed=changedFromBake();
    $$('table.baked').forEach(t=>{if(t.id==='compare-table')return;t.hidden=changed});
    if(!changed){
      $('#answer-heading').textContent=bakedHeading;
      $('#quick-answer').textContent=bakedAnswer;
      return;
    }
    if(mode==='compare'&&lastCompare){
      $('#answer-heading').textContent='Your estimate';
      $('#quick-answer').textContent=compareAnswer(lastCompare);
      return;
    }
    $('#answer-heading').textContent='Your estimate';
    $('#quick-answer').textContent=`Estimated FY${fy} take-home is ${F.fmtAUD(r.takeHome)} a year (${F.fmtAUD(r.weeklyTakeHome)} a week) from ${F.fmtAUD(r.annualEx)} taxable revenue before deductions. This is an estimate, not advice.`;
  }
  function compareAnswer(c){
    const salaryLabel=c.salaryIncludesSuper?`${F.fmtAUD(c.enteredSalary)} package including 12% super`:`${F.fmtAUD(c.enteredSalary)} base salary`;
    return `A ${salaryLabel} is worth about ${F.fmtAUD(c.paygBenefit)} a year in take-home plus employer super in FY${fy}. The break-even contractor day rate is ${F.fmtAUD2(c.breakevenDayEx)} ex GST (${F.fmtAUD2(c.breakevenDayInc)} inc GST) over ${c.days} billable days. At the entered contractor rate, take-home after a 12% super set-aside is ${F.fmtAUD(c.contractorNet)}, a difference of ${F.fmtAUD(c.netDifference)} versus PAYG. This is an estimate, not advice.`;
  }
  function fillCompare(c){
    const emp=c.employee, con=c.contractor;
    const pairs={
      '#out-breakeven-ex':F.fmtAUD2(c.breakevenDayEx)+' /day ex GST',
      '#out-breakeven-inc':F.fmtAUD2(c.breakevenDayInc),
      '#cmp-payg-gross':F.fmtAUD(c.baseSalary),
      '#cmp-con-gross':F.fmtAUD(con.annualEx),
      '#cmp-payg-super':F.fmtAUD(emp.employerSuper),
      '#cmp-con-super':F.fmtAUD(con.superSetAside),
      '#cmp-payg-ded':F.fmtAUD(emp.deductions),
      '#cmp-con-ded':F.fmtAUD(con.deductions),
      '#cmp-payg-tax':F.fmtAUD(emp.tax),
      '#cmp-con-tax':F.fmtAUD(con.tax),
      '#cmp-payg-med':F.fmtAUD(emp.medicare),
      '#cmp-con-med':F.fmtAUD(con.medicare),
      '#cmp-payg-help':F.fmtAUD(emp.helpRepayment),
      '#cmp-con-help':F.fmtAUD(con.helpRepayment),
      '#cmp-payg-take':F.fmtAUD(emp.takeHome),
      '#cmp-con-take':F.fmtAUD(con.takeHome),
      '#cmp-payg-month':F.fmtAUD(c.paygTakeHomeMonthly),
      '#cmp-con-month':F.fmtAUD(c.contractorTakeHomeMonthly),
      '#cmp-payg-week':F.fmtAUD(c.paygTakeHomeWeekly),
      '#cmp-con-week':F.fmtAUD(c.contractorTakeHomeWeekly),
      '#cmp-payg-cash':F.fmtAUD(c.paygCashAfterSuper),
      '#cmp-con-cash':F.fmtAUD(c.contractorCashAfterSuper),
      '#cmp-payg-benefit':F.fmtAUD(c.paygTotalPackage),
      '#cmp-con-benefit':F.fmtAUD(c.contractorTotalPackage),
      '#cmp-diff':F.fmtAUD(c.netDifference)
    };
    Object.entries(pairs).forEach(([s,v])=>{const el=$(s);if(el)el.textContent=v});
    $('#compare-summary').textContent=compareAnswer(c);
  }
  function compareState(){
    return F.comparePaygContractor({
      salary:Number(salary.value)||0,
      contractorAmount:Number(rate.value)||0,
      days:currentDays(),
      deductions:Number(ded.value)||0,
      fy,hasHelp:help.checked,
      salaryIncludesSuper:salaryType==='package',
      gstInclusive,
      hoursPerDay:Number(hours.value)||CFG.default_hours_per_day,
      contractorMode:contractorUnit(),
      useBreakevenRate:false
    });
  }
  function singleBreakdown(r,solved){
    const lines=[
      `AU Freelancer Calc — FY${fy} estimate only, not tax advice`,
      `Mode: ${mode}`,
      `Billable days: ${r.days}`,
      solved!=null?`Required day rate ex GST: ${F.fmtAUD2(solved)}`:`Entered amount: ${amount.value}`,
      `GST: ${gstInclusive?'inclusive':'exclusive'}`,
      `Annual ex GST: ${F.fmtAUD(r.annualEx)}`,
      `Annual inc GST: ${F.fmtAUD(r.annualIncl)}`,
      `GST / year: ${F.fmtAUD(r.annualGst)}`,
      `Deductions: ${F.fmtAUD(r.deductions)}`,
      `Taxable income: ${F.fmtAUD(r.taxable)}`,
      `Income tax: ${F.fmtAUD(r.tax)}`,
      `Medicare levy: ${F.fmtAUD(r.medicare)}`,
      `HELP/HECS: ${F.fmtAUD(r.helpRepayment)}`,
      `Take-home / year: ${F.fmtAUD(r.takeHome)}`,
      `Take-home / month: ${F.fmtAUD(r.takeHome/12)}`,
      `Take-home / week: ${F.fmtAUD(r.weeklyTakeHome)}`,
      mode==='employee'?`Employer super: ${F.fmtAUD(r.employerSuper)}`:`Super set-aside: ${F.fmtAUD(r.superSetAside)}`,
      `Take-home after super set-aside: ${F.fmtAUD(r.takeHomeAfterSuper)}`,
      'MLS, tax offsets, family/SAPTO thresholds and company/PSI structures are excluded.'
    ];
    return lines.join('\n');
  }
  function compareBreakdown(c){
    const emp=c.employee, con=c.contractor;
    return [
      `AU Freelancer Calc — Contractor vs PAYG comparison`,
      `FY${fy} estimate only, not tax, financial or legal advice`,
      `PAYG: ${c.salaryIncludesSuper?F.fmtAUD(c.enteredSalary)+' package incl. 12% super ('+F.fmtAUD(c.baseSalary)+' base)':F.fmtAUD(c.enteredSalary)+' base salary'}`,
      `Contractor: ${F.fmtAUD2(contractorUnit()==='hourly'?con.hourlyEx:con.dayEx)} /${contractorUnit()==='hourly'?'hour':'day'} ex GST over ${c.days} billable days`,
      `Break-even day rate: ${F.fmtAUD2(c.breakevenDayEx)} ex GST / ${F.fmtAUD2(c.breakevenDayInc)} inc GST`,
      '',
      'Item | PAYG employee | ABN contractor',
      `Gross | ${F.fmtAUD(c.baseSalary)} | ${F.fmtAUD(con.annualEx)}`,
      `Super | ${F.fmtAUD(emp.employerSuper)} employer | ${F.fmtAUD(con.superSetAside)} set-aside`,
      `Deductions | ${F.fmtAUD(emp.deductions)} | ${F.fmtAUD(con.deductions)}`,
      `Income tax | ${F.fmtAUD(emp.tax)} | ${F.fmtAUD(con.tax)}`,
      `Medicare | ${F.fmtAUD(emp.medicare)} | ${F.fmtAUD(con.medicare)}`,
      `HELP/HECS | ${F.fmtAUD(emp.helpRepayment)} | ${F.fmtAUD(con.helpRepayment)}`,
      `Net annual take-home | ${F.fmtAUD(emp.takeHome)} | ${F.fmtAUD(con.takeHome)}`,
      `Net monthly take-home | ${F.fmtAUD(c.paygTakeHomeMonthly)} | ${F.fmtAUD(c.contractorTakeHomeMonthly)}`,
      `Net weekly take-home | ${F.fmtAUD(c.paygTakeHomeWeekly)} | ${F.fmtAUD(c.contractorTakeHomeWeekly)}`,
      `Cash to pocket (after super) | ${F.fmtAUD(c.paygCashAfterSuper)} | ${F.fmtAUD(c.contractorCashAfterSuper)}`,
      `Total package (cash + super) | ${F.fmtAUD(c.paygTotalPackage)} | ${F.fmtAUD(c.contractorTotalPackage)}`,
      `Net difference (contractor cash after super − PAYG total package) | ${F.fmtAUD(c.netDifference)}`,
      '',
      'Unpaid leave, public holidays and sick/personal leave are represented by billable days (default 220).',
      'MLS, tax offsets, family/SAPTO thresholds and company/PSI structures are excluded.'
    ].join('\n');
  }
  async function copyText(text,btn){
    try{
      await navigator.clipboard.writeText(text);
      if(btn){const prev=btn.textContent;btn.textContent='Copied';setTimeout(()=>btn.textContent=prev,1600)}
    }catch(e){
      const ta=document.createElement('textarea');ta.value=text;document.body.appendChild(ta);ta.select();document.execCommand('copy');ta.remove();
      if(btn){const prev=btn.textContent;btn.textContent='Copied';setTimeout(()=>btn.textContent=prev,1600)}
    }
  }
  function recalc(trackChange){
    const d=currentDays(),dx=Number(ded.value)||0,h=Number(hours.value)||CFG.default_hours_per_day;
    if(mode==='compare'){
      lastCompare=compareState();
      fillCompare(lastCompare);
      updateBaked(lastCompare.contractor);
      $('#gst-threshold-hint').hidden=lastCompare.contractor.annualEx>=CFG.gst_registration_threshold;
      sync();
      if(trackChange){clearTimeout(calcTimer);calcTimer=setTimeout(()=>track('calc_change',{mode,fy}),600)}
      return;
    }
    const n=Number(amount.value)||0;
    let r,solved=null;
    if(mode==='target'){solved=F.solveDayRateForWeeklyTakeHome(n,d,dx,fy,help.checked);r=F.calculate({mode:'day',amount:solved,days:d,deductions:dx,fy,hasHelp:help.checked,gstInclusive:false})}
    else r=F.calculate({mode,amount:n,days:d,deductions:dx,fy,hasHelp:help.checked,gstInclusive,hoursPerDay:h});
    lastSingle={r,solved};
    $('#solved-card').hidden=mode!=='target';if(solved!==null){$('#out-solved').textContent=F.fmtAUD(solved)+' /day';$('#out-solved-inc').textContent=F.fmtAUD(solved*(1+CFG.gst_rate))}
    $('#equivalent-card').hidden=mode!=='employee';if(mode==='employee')$('#out-equivalent').textContent=F.fmtAUD(F.solveContractorDayRateForEmployeeSalary(n,d,dx,fy,help.checked))+' /day ex GST';
    const pairs={"#out-annual-ex":F.fmtAUD(r.annualEx),"#out-annual-inc":F.fmtAUD(r.annualIncl),"#out-day-ex":F.fmtAUD2(r.dayEx),"#out-day-inc":F.fmtAUD2(r.dayIncl),"#out-gst-annual":F.fmtAUD(r.annualGst),"#out-weekly":F.fmtAUD(r.weeklyGrossEx),"#out-tax":F.fmtAUD(r.tax),"#out-medicare":F.fmtAUD(r.medicare),"#out-help":F.fmtAUD(r.helpRepayment),"#out-takehome":F.fmtAUD(r.takeHome),"#out-takehome-week":F.fmtAUD(r.weeklyTakeHome),"#out-eff":F.fmtPct(r.effectiveRate),"#out-super":F.fmtAUD(mode==='employee'?r.employerSuper:r.superSetAside),"#out-takehome-super":F.fmtAUD(r.takeHomeAfterSuper),"#out-days":String(r.days)};Object.entries(pairs).forEach(([s,v])=>$(s).textContent=v);
    $('#super-label').textContent=mode==='employee'?`Employer super on top (${CFG.sg_rate*100}%)`:`Super set-aside (${CFG.sg_rate*100}%)`;$('#help-card').hidden=!help.checked;$('#gst-threshold-hint').hidden=mode==='employee'||r.annualEx>=CFG.gst_registration_threshold;
    updateBaked(r);sync();if(trackChange){clearTimeout(calcTimer);calcTimer=setTimeout(()=>track('calc_change',{mode,fy}),600)}
  }
  function setMode(value,user){
    mode=MODES.includes(value)?value:'day';
    if(mode==='target'||mode==='employee'||(mode==='compare'&&compareFrom==='salary'))gstInclusive=false;
    updateControls();recalc(user);if(user)track('mode_change',{mode});
  }
  function setGst(value){if(mode==='target'||mode==='employee'||(mode==='compare'&&compareFrom==='salary'))return;gstInclusive=value;updateControls();recalc(true)}
  function setFy(value){if(CFG.years[value])fy=value;updateControls();recalc(true)}
  function setSalaryType(value){salaryType=value==='package'?'package':'base';updateControls();recalc(true)}
  function setCompareFrom(value){
    compareFrom=['salary','day','hourly'].includes(value)?value:'salary';
    if(compareFrom==='salary')gstInclusive=false;
    updateControls();recalc(true);
  }
  amount.value=params.get('amount')||(saved&&saved.amount)||preset.amount;
  days.value=params.get('days')||(saved&&saved.days)||preset.days||CFG.default_days;
  ded.value=params.get('ded')||(saved&&saved.ded)||'0';
  hours.value=params.get('hours')||(saved&&saved.hours)||CFG.default_hours_per_day;
  help.checked=(params.get('help')||(saved&&saved.help)||preset.help||'0')==='1';
  salary.value=params.get('salary')||(saved&&saved.salary)||preset.salary;
  rate.value=params.get('rate')||(saved&&saved.rate)||preset.rate;
  $$('[data-mode]').forEach(b=>b.addEventListener('click',()=>setMode(b.dataset.mode,true)));
  $$('[data-gst]').forEach(b=>b.addEventListener('click',()=>setGst(b.dataset.gst==='inc')));
  $$('[data-fy]').forEach(b=>b.addEventListener('click',()=>setFy(b.dataset.fy)));
  $$('[data-salary-type]').forEach(b=>b.addEventListener('click',()=>setSalaryType(b.dataset.salaryType)));
  $$('[data-compare-from]').forEach(b=>b.addEventListener('click',()=>setCompareFrom(b.dataset.compareFrom)));
  [amount,days,ded,hours,help,salary,rate].forEach(el=>el.addEventListener('input',()=>recalc(true)));
  $('#fill-breakeven')?.addEventListener('click',()=>{
    const c=compareState();
    if(contractorUnit()==='hourly'){
      const hourlyEx=c.breakevenHourlyEx;
      rate.value=(gstInclusive?hourlyEx*(1+CFG.gst_rate):hourlyEx).toFixed(2);
    }else{
      rate.value=(gstInclusive?c.breakevenDayInc:c.breakevenDayEx).toFixed(2);
    }
    recalc(true);
  });
  $('#fill-equivalent-salary')?.addEventListener('click',()=>{
    salary.value=F.solvePaygSalaryForContractor(Number(rate.value)||0,currentDays(),Number(ded.value)||0,fy,help.checked,gstInclusive,Number(hours.value)||CFG.default_hours_per_day,contractorUnit(),salaryType==='package').toFixed(2);
    recalc(true);
  });
  function printPage(){track('print',{mode,fy});window.print()}
  $('#print-btn')?.addEventListener('click',printPage);
  $('#print-compare-btn')?.addEventListener('click',printPage);
  $('#copy-btn')?.addEventListener('click',()=>{if(lastSingle)copyText(singleBreakdown(lastSingle.r,lastSingle.solved),$('#copy-btn'))});
  $('#copy-compare-btn')?.addEventListener('click',()=>{if(lastCompare)copyText(compareBreakdown(lastCompare),$('#copy-compare-btn'))});
  $('#hero-cta')?.addEventListener('click',e=>{e.preventDefault();const field=mode==='compare'?salary:amount;field.focus();field.select();field.scrollIntoView({block:'center'})});
  $('#next-print')?.addEventListener('click',()=>printPage());
  const form=$('#lead-form'),msg=$('#form-msg');form?.addEventListener('submit',async e=>{e.preventDefault();msg.textContent='';msg.className='form-msg';const fd=new FormData(form);if(!fd.get('form-name'))fd.set('form-name','lead');try{const res=await fetch('/',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams(fd)});if(!res.ok)throw new Error();msg.classList.add('ok');msg.textContent='Thanks — you are on the tips list.';form.reset();track('lead_submit')}catch(err){msg.classList.add('err');msg.textContent='Could not submit. Please try again in a minute.'}});
  setMode(mode,false);
})();
