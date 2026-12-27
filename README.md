# Rocket Risk Analyzer
Vibe coded project for my cert

## Rocket Risk Analyzer local preview

Double-click run.cmd on Windows. Leave the terminal open while using the app.
Try Run simulations with the bundled example, or upload a trusted .ork containing
a saved simulation. First startup loads the motor database and may take a minute.

### Fresh installation

Use 64-bit Python 3.12 and OpenRocket 24.12 for Windows. If installed outside
C:\Program Files\OpenRocket set OPENROCKET_HOME to the installation folder.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\run.cmd
```

Run test_engine.py and smoke.py with the virtual environment's Python for the
engine and dashboard checks. JPype calls the installed OpenRocket core directly.

### Scope

Only single-branch simulations with average wind are supported. Each trial
samples mean wind uniformly between max(0, baseline - variation) and baseline
+ variation in m/s. The seed repeats these draws. Engine outputs can vary.
Edit the design and recovery configuration in OpenRocket before importing.
Results apply to a circular boundary centered on launch and ground impact
speed only. The initial limits are demo values. Review all warnings and
export before changing designs. No hardware failure or certification model
is included. Validation against actual flight data is pending.

### Design uncertainty

Both percentage ranges default to zero to preserve the imported model.
Mass variation scales structural component masses together, excluding motors.
The app checks the resulting OpenRocket structural mass each trial and stops
if the requested scaling cannot be reproduced. Parachute variation samples
a constant Cd for the selected canopy around its imported value, leaving
diameter and deployment unchanged. Both draws are independent and uniform.
Each batch uses a disposable copy. CSV columns structure_kg and parachute_cd
record the trial inputs. No reliability or manufacturing tolerances are assumed.

### Flight envelopes

After running, select Flight envelopes beside Landing map. Charts show
altitude, vertical velocity and vertical acceleration interpolated onto
a shared elapsed-time grid with finer spacing early in flight. Hover for
the median, pointwise 5th and 95th percentiles and available trial count.
Landed flights drop out, so late values may represent very few trials.
These are simulated ranges, not confidence intervals or peak-load estimates.
Run test_envelopes.py to check interpolation and unequal landing times.

### Sensitivity

The Sensitivity tab ranks sampled inputs separately for drift and impact
speed by absolute Spearman correlation. The bars retain the sign. Fixed
inputs are omitted. Results depend on the ranges and sample size. They do
not estimate causal effects or percentages of risk. Run test_sensitivity.py
to check ties, missing data and constant outcomes.

### Failure analysis

After running, select Failure analysis. The chart splits failed trials into
radius only, speed only and both. Each trial appears once. The summary
metrics above the tabs include overlaps. Equality with a limit passes.
Use the trial selector for measurements and warnings. The reason column
is also included in the CSV. Warning counts are per trial and do not
change the pass criteria.

The convergence plot uses pointwise 95% Wilson intervals for independent
binary outcomes under the selected sampling assumptions. These intervals
exclude model error and are not a guarantee of flight safety. Run
test_failures.py for classification, warning and interval checks.
