# Rocket Risk Analyzer

Run Monte Carlo simulations on an OpenRocket design to see **where the rocket lands**, **how fast it hits the ground**, and **which inputs track those outcomes**. Compare designs and download a report or the individual trials.

[Setup](#setup) · [First run](#first-run) · [Settings](#settings) · [Results](#results) · [Exports](#exports) · [Development](#development)

> **Scope**
> The analyzer checks landing distance and ground impact speed. The default limits are examples. The model has no hardware failure analysis, has yet to be validated against flight data, and cannot establish flight safety or certification eligibility.

## Streamlit Community Cloud

On [Streamlit Community Cloud](https://share.streamlit.io/), choose **Create app** and paste the [cloud entry point](https://github.com/Rxn321/Rocket-Risk-Analyzer/blob/streamlit-demo/cloud_app.py) as the GitHub URL. Check the settings below before selecting **Deploy**.

| Setting | Value |
| --- | --- |
| Repository | `Rxn321/Rocket-Risk-Analyzer` |
| Branch | `streamlit-demo` |
| Main file | `cloud_app.py` |
| Python | 3.12 |

Use **Example results** to explore 50 saved OpenRocket flights without starting Java. Adjust the recovery limits to see how the pass rate changes. The sample uses seed 42, ±1 m/s wind variation, ±5% structural mass and ±10% parachute Cd.

**Live simulation** runs the bundled example with up to 50 trials and all three wind modes. The first run downloads the [OpenRocket 24.12 JAR](https://github.com/openrocket/openrocket/releases/tag/release-24.12) and checks its SHA-256 digest. The app runs one worker at a time per server process, with a 384 MiB Java heap and a 90-second worker timeout. If the host cannot run Java, the saved results remain available. No uploads or API keys are needed.

Keep `app.py` for local use with trusted designs. The public entry point is `cloud_app.py`.

## Setup

Use Windows with **64-bit Python 3.12** and **OpenRocket 24.12** installed. The app uses the Java runtime bundled with OpenRocket.

**Already set up?** Double-click `run.cmd`. Leave the terminal open while you use the dashboard. The motor database can take a minute to load on first startup.

For a fresh install, open PowerShell in the project folder and run these commands.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade "pip>=26.3.1"
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\run.cmd
```

If OpenRocket is installed outside `C:\Program Files\OpenRocket`, set `$env:OPENROCKET_HOME = "D:\Apps\OpenRocket"` to your installation folder before running `.\run.cmd` in the same terminal.

<details>
<summary>Running from VS Code</summary>

Open the project folder, install the Python Debugger extension, press **F5**, and select **Rocket Risk Analyzer**. You can also run `.\run.cmd` in the integrated PowerShell terminal. Open the URL printed by the launcher. Running `app.py` directly skips the launcher.

</details>

## First run

1. Start with the bundled **A simple model rocket** example or upload a trusted `.ork` file under **Trusted local design**.
2. Choose a saved **Simulation**. The app supports single-branch flights with the **average wind** model. Edit the rocket, deployment settings, or flight conditions in OpenRocket before importing.
3. Review the preview. It shows the simulation, structural mass excluding motors, selected parachute, and mean wind from the file.
4. Set the recovery limits and sampling ranges in the sidebar. Select **Run simulations**.
5. Check **Within both limits**, then open **Failure analysis** to investigate any misses. Export the batch before changing designs.

## Settings

Each batch uses a copy of the imported design with sampled inputs. The original file stays unchanged.

| Sidebar control | Default | What it changes |
| --- | --- | --- |
| Recovery radius | 25 m | Maximum horizontal distance from launch to landing. |
| Max impact speed | 6 m/s | Maximum speed at ground impact. |
| Wind variation | ±1 m/s | Samples mean wind uniformly around the file average. The lower bound stops at zero. |
| Structure mass | ±0% | Scales structural component masses together. Motors stay unchanged. |
| Parachute drag coefficient | ±0% | Varies the selected canopy’s drag coefficient (Cd). Diameter and deployment stay fixed. |
| Trials | 50 | Runs between 1 and 10,000 simulated flights per batch. |
| Sampling seed | 42 | Repeats the sampled inputs for the same settings. Engine outputs can still vary. |

Under **Design uncertainty**, both percentage ranges accept 0–90%. Zero preserves the imported model. Nonzero ranges use independent uniform draws. If the design has multiple parachutes, use **Parachute to vary** to choose one. The batch stops if OpenRocket cannot reproduce the requested structural mass.

### Wind sampling

Open **Wind sampling** in the sidebar and choose **Wind mode**. Start with a saved average-wind simulation in all three modes.

| Mode | How to use it |
| --- | --- |
| **Simple** | Keep the file average and set the wind variation in m/s or mph. This is the default. |
| **Manual** | Enter one speed and direction for the entire flight. |
| **Altitude profile** | Edit the table above the preview. Start at zero and add up to 50 rows in increasing height above launch. OpenRocket interpolates between levels and holds the last wind above the top row. |

Enter the direction the wind **comes from**, clockwise from north. For example, 90° means wind from the east. Heights use metres or feet, and speeds use m/s or mph.

Manual and profile modes use no added turbulence. Leave **Wind speed ± (%)** at zero for fixed winds. At 10%, each trial draws one multiplier between 0.9 and 1.1 for all speeds together. Directions stay fixed. Run simulations again after editing.

For these modes, the wind reading in each trial is the launch speed. The trial CSV includes the original levels and the sampled multiplier (`wind_factor`). Sensitivity tracks that multiplier even if the wind at launch is calm.

**Display preferences**
Dark mode and metric units are the defaults. Switch off **Dark mode** for the light theme. Turn on **Imperial units** for feet, ft/s, ft/s², mph, pounds, inches, and miles. Switching themes or units preserves results and saved comparisons. Calculations use SI units. Run a new batch after changing simulation inputs or limits.

## Results

A trial passes when **both** drift and impact speed are at or below their limits. Equality passes. OpenRocket warnings appear separately and do not change the result.

**Outside radius** and **Above speed limit** can count the same trial. For example, if 8 trials land outside the radius, 5 exceed the speed limit, and 2 do both, then **11 trials fail**.

| Tab | What to look for |
| --- | --- |
| **Landing map** | See landing points relative to launch and the recovery circle. Hover for trial inputs, drift, and speed. A point inside the circle can still fail the speed check. |
| **Failure analysis** | Count each failed trial once under radius only, speed only, or both. Select **Inspect a failed trial** for measurements and warnings. Review warning counts and watch how the pass rate changes as trials accumulate. |
| **Flight envelopes** | Explore altitude, vertical velocity, and vertical acceleration over time. Hover for the median, 5th–95th percentile range, and number of flights still airborne. |
| **Sensitivity** | See which sampled inputs have the strongest associations with drift and impact speed. Run at least three trials and vary at least one input. |
| **Compare designs** | Save named summaries and compare settings and outcomes side by side. |
| **Trials** | Inspect individual inputs, landing coordinates, drift, impact speed, status, failure reason, and warnings. |

### Recovery insights

Below the three metrics, expand **Recovery insights** to see how many trials exceeded the radius, speed, or both. Each failed trial counts once. The panel opens automatically with suggestions when **more than 50%** fail.

| Failed trials | Panel status |
| --- | --- |
| Up to 10% | Low simulated failure rate |
| Over 10% through 50% | Review recommended |
| Over 50% and below 80% | Improvements recommended |
| 80% or more | Major review recommended |

The largest failure category guides the first suggestion. Ties prompt a review of both outcomes. The panel flags simulation warnings and highlights the strongest input association for each relevant outcome when there are at least 10 trials and the absolute Spearman correlation reaches 0.5. These are display rules, not safety thresholds or proof of a cause.

### Geographic map

The local scatter plot works offline. Enable **Show geographic map** to overlay **Points** or a **Heatmap** on Esri World Imagery. Online tile requests reveal the displayed area to the imagery provider.

- Verify the launch coordinates. The file may contain defaults. Moving the map origin shifts the overlay without rerunning the flight.
- Scroll to zoom within the snapshot and double-click to reset. Warmer heatmap colors mean more landings clustered together at the current zoom. Use **Retry imagery** if tiles are missing.
- The nearest listed town, country, and approximate straight-line distance provide local context. The town label cannot verify an address or jurisdiction.

### Compare two runs

1. Open **Compare designs**, enter a **Run name**, and select **Save for comparison**.
2. Change settings or upload a different design in the same browser tab. Run another batch and save it under a different name.
3. Review the table. For a design comparison, keep limits, wind ranges, uncertainty percentages, trial counts, and seeds consistent. The app flags differences.
4. Choose **Export comparison** before refreshing or closing the tab. To discard one entry, expand **Remove a saved run**.

Only summaries are saved in the browser session. Export individual trials separately for each batch.

<details>
<summary>How to interpret the statistics</summary>

- **Pass rate** uses a 95% Wilson interval at each trial count. It describes sampling uncertainty under independent trials and excludes model error.
- **Flight envelopes** use a shared time grid with finer spacing early in flight. Landed flights drop out, so late values may represent very few trials. The shaded ranges describe simulated values at each instant. They cannot estimate peak loads or confidence intervals.
- **Sensitivity** ranks inputs by absolute Spearman correlation and keeps the sign on each bar. Positive values mean higher inputs tend to accompany higher outcomes. Negative values mean the reverse. Fixed inputs are omitted. Results depend on sample size and chosen ranges, can miss curved relationships, and cannot establish causation.

</details>

## Exports

| Download | Where | Contents |
| --- | --- | --- |
| **Download PDF report** | Above the results tabs | One printable page with design, settings, limits, warnings, local landing plot, and failure summary. |
| **Export trials** | Trials | `recovery.csv` with one row per simulated flight. |
| **Export comparison** | Compare designs | `comparison.csv` with one row per saved run. |

All exports use the current display units. CSV measurement headers include units. The PDF keeps a light background and uses the completed batch without rerunning flights or fetching map tiles.

## Security and privacy

- Use the local launcher and trusted designs. Keep the app on localhost. It has no user authentication or isolated simulation workers.
- Uploads are limited to 10 MiB, with up to 32 MiB of expanded XML. For ZIP files the loader reads only `rocket.ork` and skips attachments such as decals. Remove simulation extensions and listeners before importing.
- The JVM heap is limited to 1 GiB. Batches check a ten-minute deadline between trials. A single slow trial can run past that deadline.
- Satellite imagery is optional. Leave **Show geographic map** off to keep the map area private.
- CSV downloads prefix formula-like text with an apostrophe. Keep downloaded reports and design files private. Git ignore rules only protect untracked files.

## Development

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
foreach ($check in 'test_security','test_envelopes','test_failures','test_insights','test_sensitivity','test_geography','test_report','test_units','test_engine','test_cloud','smoke') {
    .\.venv\Scripts\python.exe -m "tests.$check"
    if ($LASTEXITCODE -ne 0) { throw "$check failed" }
}
```

## Map credits

The overlay uses [OpenRocket east/north offsets](https://github.com/openrocket/openrocket/blob/release-24.12/core/src/main/java/info/openrocket/core/util/GeodeticComputationStrategy.java) and a spherical Earth approximation. Satellite imagery comes from Esri World Imagery. Town lookup runs locally using the `geonamescache` cities1000 dataset from [GeoNames](https://www.geonames.org/) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
