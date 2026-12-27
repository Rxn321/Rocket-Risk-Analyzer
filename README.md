# Rocket Risk Analyzer
Vibe coded project for my cert

## Rocket Risk Analyzer local preview

Double-click run.cmd on Windows. Leave the terminal open while using the app.
Try Run simulations with the bundled example, or upload a trusted .ork containing
a saved simulation. First startup loads the motor database and may take a minute.

### VS Code

Open Rocket-Risk-Analyzer as the workspace folder. Use F5 with the Python
Debugger extension and select Rocket Risk Analyzer, or run `.\run.cmd` in
the integrated PowerShell terminal. Use the URL printed by the new process.
Running app.py directly skips the Streamlit launcher.

### Fresh installation

Use 64-bit Python 3.12 and OpenRocket 24.12 for Windows. If installed outside
C:\Program Files\OpenRocket set OPENROCKET_HOME to the installation folder.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\run.cmd
```

### Project layout

- `run.cmd` launches the Windows app via `python -m rocket_risk`.
- `app.py` defines the Streamlit dashboard.
- `rocket_risk/` contains the launcher, OpenRocket integration and analysis modules.
- `tests/` contains engine, analysis and dashboard checks.
- `.runtime/` holds local diagnostics and logs excluded from Git.

### Run checks

From the project root with the virtual environment installed, run each check
in its own Python process so the engine and dashboard can each start Java.

```powershell
foreach ($check in 'test_envelopes','test_failures','test_sensitivity','test_geography','test_report','test_units','test_engine','smoke') {
    .\.venv\Scripts\python.exe -m "tests.$check"
    if ($LASTEXITCODE -ne 0) { throw "$check failed" }
}
```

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
Each batch uses a disposable copy. CSV columns for structural mass and parachute_cd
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

### Compare designs

Run a batch, open **Compare designs**, name the run and choose **Save for comparison**.
Change the settings or upload another file in the same browser session, run the
next batch and save it under another name. The comparison table places runs
side by side. Export the CSV before refreshing or closing the tab. Only summary
values are saved in session memory. Export individual trials separately.

Keep recovery limits, wind ranges, uncertainty percentages, trial counts and seeds
consistent when comparing designs. The dashboard flags differences in these fields.
The same seed repeats input draws but does not guarantee identical engine behavior.

### Geographic landing map

Under Landing map, enable Show geographic map to load online tiles. Python
fetches a satellite snapshot from Esri for the displayed region.
The interactive overlay works without WebGL. Zoom stays within the snapshot.
Missing tiles appear dark and can be retried. Leave this off for local plots.
Check the launch coordinates because the file may contain defaults.
The overlay uses [OpenRocket east/north offsets](https://github.com/openrocket/openrocket/blob/release-24.12/core/src/main/java/info/openrocket/core/util/GeodeticComputationStrategy.java)
and a spherical Earth approximation. Editing the origin moves the overlay
without rerunning the simulation. For new flight conditions edit the file
and rerun. The heatmap shows relative density at the current zoom.

### PDF recovery report

After a batch completes, select **Download PDF report** above the result tabs.
The single-page PDF summarizes that batch, including the file and design names,
limits, sampling settings, warning counts, local landing positions and failures.
It uses the completed trials without running more simulations or requesting map
tiles. The plot colors reflect both recovery checks. Review warnings and export
the CSV separately for trial details. The report does not certify a flight.

### Display and map location

Use **Dark mode** in the sidebar to switch themes for this browser session.
The PDF retains a light background for printing. Open **Landing map** and
enable **Show geographic map** to see the map center in degrees and the nearest
listed town, country and approximate straight-line distance. The town label
is a reference point, not a verified address or jurisdiction.

Place names come from [GeoNames](https://www.geonames.org/) via geonamescache
using its cities1000 dataset, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The lookup runs locally. Satellite imagery still requires external tile requests.

### Units

Switch **Imperial units** on in the sidebar for feet, ft/s, ft/s², mph for wind,
pounds for structural mass, inches for parachutes and miles for distance to town.
Metric is the default. Switching display units preserves the batch and saved
comparisons. OpenRocket and recovery checks use the original SI values.

Trial and comparison CSV exports include units in measurement column headers.
The PDF uses the current display units. If you edit an input, select Run
simulations to generate a new batch.
