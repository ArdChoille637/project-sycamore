# Contributing to Project Sycamore

Thanks for helping improve the models, experiments, and documentation. Contributions that make
results more reproducible or clarify model limitations are especially useful.

## Find a focused contribution

- Read [STATUS.md](STATUS.md) for active questions, known limitations, and the current resume point.
- For a substantial or scientific change, open an issue first to agree on the question and validation
  criteria. Small documentation fixes can go straight to a pull request.
- Keep each pull request focused. Describe the scientific or engineering motivation, what changed,
  and any assumptions or limitations.

## Run and validate

Follow the setup and quickstart instructions in [README.md](README.md). Run the checks relevant to
the code you changed; for example:

```bash
python 02_fire/rothermel_ca.py --validate
python 03_swarm/validate_mlx.py
```

MLX is optional for the NumPy reference paths and requires a supported Apple-Silicon environment for
Metal acceleration. State which backend and hardware you used, and distinguish a skipped check from a
passing one.

For simulation results, include the command, parameter changes, grid or agent count, timestep or
number of steps, and runtime when relevant. Cite external data or scientific sources, preserve units,
and label exploratory or qualitative results as such. Do not present model output as operational
wildfire guidance.

## Pull request checklist

- [ ] The change has a clear purpose and stays within the stated scope.
- [ ] Relevant validation commands and their outcomes are included.
- [ ] New assumptions, data sources, and known limitations are documented.
- [ ] Generated figures or benchmark numbers identify the scenario and compute backend.

There is no expectation that every change runs every expensive simulation. Explain what you did run
and why any relevant check could not be run.
