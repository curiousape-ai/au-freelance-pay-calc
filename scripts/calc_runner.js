// Reads calc cases as JSON on stdin, prints AUCalc.calculate results as JSON.
// Used by check_parity.py to compare the browser engine against taxlib.py.
const fs = require("fs");
const path = require("path");
const HERE = __dirname;
const window = {
  AU_CALC_CONFIG: JSON.parse(fs.readFileSync(path.join(HERE, "cfg.json"), "utf8")),
};
eval(fs.readFileSync(path.join(HERE, "embedded", "calc.js"), "utf8"));
const cases = JSON.parse(fs.readFileSync(0, "utf8"));
const out = cases.map((c) => {
  if (c.mode === "solve") {
    return { solved: window.AUCalc.solveDayRateForWeeklyTakeHome(c.amount, c.days, c.deductions, c.fy, c.hasHelp) };
  }
  if (c.mode === "breakeven") {
    return {
      solved: window.AUCalc.solveBreakevenContractorDayRate(
        c.amount,
        c.days,
        c.deductions,
        c.fy,
        c.hasHelp,
        c.salaryIncludesSuper,
        c.employeeDeductions
      ),
    };
  }
  if (c.mode === "payg_equiv") {
    return {
      solved: window.AUCalc.solvePaygSalaryForContractor(
        c.amount,
        c.days,
        c.deductions,
        c.fy,
        c.hasHelp,
        c.gstInclusive,
        c.hoursPerDay,
        c.contractorMode,
        c.salaryIncludesSuper,
        c.employeeDeductions
      ),
    };
  }
  if (c.mode === "compare") {
    return window.AUCalc.comparePaygContractor({
      salary: c.salary,
      contractorAmount: c.contractorAmount,
      days: c.days,
      deductions: c.deductions,
      fy: c.fy,
      hasHelp: c.hasHelp,
      salaryIncludesSuper: c.salaryIncludesSuper,
      gstInclusive: c.gstInclusive,
      hoursPerDay: c.hoursPerDay,
      contractorMode: c.contractorMode,
      employeeDeductions: c.employeeDeductions,
      useBreakevenRate: c.useBreakevenRate,
    });
  }
  return window.AUCalc.calculate(c);
});
process.stdout.write(JSON.stringify(out));
