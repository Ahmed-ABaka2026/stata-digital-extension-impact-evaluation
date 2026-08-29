*******************************************************************************
* Digital Agricultural Extension Impact Evaluation - Portfolio Workflow
* Data: Fully synthetic | Software: Stata 14+ | Dependencies: Official only
*******************************************************************************
version 14.0
clear all
set more off
set linesize 120

cd "C:/Users/HP/Documents/digital-extension-impact-portfolio"
*do code/digital_extension_workflow.do

capture mkdir "data/processed"
capture mkdir "output"
capture mkdir "output/tables"
capture mkdir "output/figures"
capture log close _all
log using "output/analysis.log", text replace


*******************************************************************************
* 1. CLEAN COHORT 2 BASELINE
*******************************************************************************
use "data/raw/baseline_cohort2_raw.dta", clear
isid farmer_id
assert _N == 1200

replace phone_type = . if phone_type == 998
generate byte female = (gender == 2) if inlist(gender, 1, 2)
generate byte brick_phone = inlist(phone_type, 1, 2) if !missing(phone_type)

local costs cost_seed cost_fertilizer cost_pesticide cost_labor             ///
    cost_irrigation_rent cost_irrigation_purchase cost_tractor_rent         ///
    cost_tractor_purchase cost_other

capture drop rice_cost_total
egen double rice_cost_total = rowtotal(`costs')

label define yesno 0 "No" 1 "Yes", replace
label values female brick_phone yesno
label variable female "Female respondent"
label variable brick_phone "General or feature phone"
label variable rice_cost_total "Total rice-production spending"
save "data/processed/baseline_cohort2_clean.dta", replace

*******************************************************************************
* 2. PREPARE COHORT 1 ENDLINE
*******************************************************************************
use "data/raw/endline_cohort1_raw.dta", clear
isid farmer_id
assert _N == 800
label define yesno 0 "No" 1 "Yes", replace
replace fertilizer_type = lower(strtrim(fertilizer_type))

foreach f in dap npk urea {
    generate byte used_`f' = .
    replace used_`f' = 0 if fertilizer_use == 0
    replace used_`f' = (fertilizer_type == "`f'") if ///
        fertilizer_use == 1 & fertilizer_type != ""
    label variable used_`f' "Applied `f' fertilizer"
    label values used_`f' yesno
}

generate double yield_reported = harvest_kg / plot_area_endline ///
    if !missing(harvest_kg, plot_area_endline) & plot_area_endline > 0
label variable yield_reported "Rice yield (kg/ha, reported area)"
save "data/processed/endline_cohort1_clean.dta", replace

*******************************************************************************
* 3. APPEND BASELINES AND MERGE OUTCOMES
*******************************************************************************
use "data/raw/baseline_cohort1_clean.dta", clear
local basevars farmer_id cohort treatment rand_strata district_id female     ///
    age_years brick_phone can_read hh_income rice_cost_total                 ///
    plot_area_reported plot_area_gps
keep `basevars'
append using "data/processed/baseline_cohort2_clean.dta", keep(`basevars')
isid farmer_id
assert _N == 2000

merge 1:1 farmer_id using "data/processed/endline_cohort1_clean.dta"
assert _merge == 3 if cohort == 1
assert _merge == 1 if cohort == 2
drop _merge

merge 1:1 farmer_id using "data/raw/remote_sensing_fullsample.dta"
assert _merge == 3
drop _merge

generate double yield_gps = harvest_kg / plot_area_gps ///
    if !missing(harvest_kg, plot_area_gps) & plot_area_gps > 0
label variable yield_gps "Rice yield (kg/ha, GPS area)"
label define arm 0 "Control" 1 "Treatment", replace
label define cohortlbl 1 "Cohort 1" 2 "Cohort 2", replace
label values treatment arm
label values cohort cohortlbl
order farmer_id cohort treatment rand_strata district_id
compress
save "data/processed/fullsample_analysis.dta", replace

*******************************************************************************
* 4. BASELINE BALANCE TABLE
*******************************************************************************
tempname BAL
postfile `BAL' str24 variable double(control_mean control_sd control_N      ///
    treatment_mean treatment_sd treatment_N difference p_value)            ///
    using "output/tables/balance_table.dta", replace

foreach v in female age_years brick_phone can_read hh_income rice_cost_total {
    quietly summarize `v' if treatment == 0
    local cm = r(mean)
    local cs = r(sd)
    local cn = r(N)
    quietly summarize `v' if treatment == 1
    local tm = r(mean)
    local ts = r(sd)
    local tn = r(N)
    quietly regress `v' treatment, vce(robust)
    local d = _b[treatment]
    local p = 2*ttail(e(df_r), abs(_b[treatment]/_se[treatment]))
    post `BAL' ("`v'") (`cm') (`cs') (`cn') (`tm') (`ts') (`tn') (`d') (`p')
}
postclose `BAL'
preserve
use "output/tables/balance_table.dta", clear
export delimited using "output/tables/balance_table.csv", replace
restore

*******************************************************************************
* 5. OUTCOME DISTRIBUTION
*******************************************************************************
quietly summarize yield_reported, detail
local p1 = r(p1)
local p99 = r(p99)
twoway                                                               ///
    (kdensity yield_reported if treatment == 0 &                     ///
        inrange(yield_reported, `p1', `p99'), lcolor(navy))           ///
    (kdensity yield_reported if treatment == 1 &                     ///
        inrange(yield_reported, `p1', `p99'), lcolor(maroon)          ///
        lpattern(dash)),                                              ///
    title("Synthetic endline yield distribution")                    ///
    subtitle("Display restricted to p1-p99")                         ///
    xtitle("Rice yield (kg/ha)") ytitle("Kernel density")            ///
    legend(order(1 "Control" 2 "Treatment") rows(1))                ///
    graphregion(color(white))
graph export "output/figures/yield_distribution.png", width(1800) replace

*******************************************************************************
* 6. INTENTION-TO-TREAT REGRESSIONS
*******************************************************************************
tempname REG
postfile `REG' str20 outcome double(effect robust_se p_value N r_squared)  ///
    using "output/tables/regression_table.dta", replace
foreach y in yield_gps yield_reported vegetation_index {
    quietly areg `y' treatment, absorb(rand_strata) vce(robust)
    local b = _b[treatment]
    local s = _se[treatment]
    local p = 2*ttail(e(df_r), abs(`b'/`s'))
    post `REG' ("`y'") (`b') (`s') (`p') (e(N)) (e(r2))
}
postclose `REG'
preserve
use "output/tables/regression_table.dta", clear
export delimited using "output/tables/regression_table.csv", replace
restore

*******************************************************************************
* 7. REPRODUCIBLE FOLLOW-UP SAMPLE AND FORM ALLOCATION
*******************************************************************************
* Six districts x two cohorts x two treatment arms x ten farmers = 240.
set seed 260827
generate double sample_random = runiform()
bysort district_id cohort treatment (sample_random farmer_id): ///
    generate int sample_rank = _n
generate byte followup_selected = sample_rank <= 10
count if followup_selected
assert r(N) == 240
table district_id cohort treatment if followup_selected, contents(freq)

* Allocate 60 farmers to each form within each cohort.
set seed 260828
generate double form_random = runiform() if followup_selected
bysort cohort (followup_selected form_random farmer_id): generate int form_rank = ///
    sum(followup_selected)
generate byte survey_form = .
replace survey_form = 1 if followup_selected & form_rank <= 60
replace survey_form = 2 if followup_selected & form_rank > 60
label define formlbl 1 "Form A" 2 "Form B", replace
label values survey_form formlbl
tabulate survey_form cohort

by cohort: egen int formA_n = total(survey_form == 1)
by cohort: egen int formB_n = total(survey_form == 2)
assert formA_n == 60 & formB_n == 60
drop formA_n formB_n sample_random sample_rank form_random form_rank

preserve
keep if followup_selected
sort district_id cohort treatment survey_form farmer_id
save "data/processed/followup_sample_240.dta", replace
export delimited using "data/processed/followup_sample_240.csv", replace
restore

save "data/processed/fullsample_with_followup_flags.dta", replace
display as result "Workflow completed successfully; all assertions passed."
log close
*******************************************************************************
* End
*******************************************************************************
