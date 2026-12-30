"""Replay the episode from the weather data or regenerate the entire study offline."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
STAGES = """benchmark study compare shutters scale rescue sensor gearing shift gravity
thaw_job edge_cases ratchet ratchet_audit accumulator explorer bank_plot""".split()


def highlights(pitch, pump):
    from gearing import cold, direct, G
    from ratchet_audit import replay
    from study import read_air, evaluate, HOURS
    from thaw_job import calls, ledger, serve

    # One cold push, then separate five-year and two-year weather experiments.
    ram = direct()[0]
    best = max((cold(-3, 12, p) for p in range(1, 41)), key=lambda r: r['shaft_J'])
    print(f"Ideal lift, 10 tonnes at -10 C     {ram['ten_tonnes_mm']:.2f} mm, {ram['load_J']:.1f} J")
    print(f"Best gear, 12 h at -3 C           {best['load_MPa']} MPa, {best['shaft_J']:.1f} J at shaft")

    north = read_air()['Lulea']
    store = replay(north, north * 0, 'episode', step=pitch)
    spring = evaluate((2, 36, 4, .9, 1), 'Lulea', north, 5)
    print(f"Ratchet, {pitch:g} mm teeth, 2021-25      {store['pushes']} pushes, "
          f"{store['drops']} drops, {store['released_Wh']:.2f} Wh total")
    print(f"Spring, 2021-25 average           {spring['annual_Wh']:.2f} Wh/year, "
          f"{spring['mean_mW']:.3f} mW net")

    test = north[sum(HOURS[:3]):]
    income = ledger((0, 8, 4, .5, 1), test, segments=128)
    job, _ = serve(income, calls(test), capacity=250, pump=pump)
    equivalent = job['litres'] * G / (.40 * 3600)
    print(f"Winch, {pump:.0%} pump, 2024-25           {job['full']}/{job['calls']} complete lifts, "
          f"{job['litres']:.2f} L including partial lifts")
    print(f"Same volume, 40% electric pump    {equivalent:.2f} Wh, "
          f"{equivalent / 10:.3f} cents at USD 1/kWh")
    print("All figures are simulations. Each line uses the assumptions in README.md.")


def full():
    # Start without precomputed results. Never overwrite the reference tables.
    folder = ROOT / 'runs'
    folder.mkdir(exist_ok=True)
    dest = Path(tempfile.mkdtemp(prefix='study-', dir=folder))
    print(f"Building in {dest}", flush=True)
    for name in ['engine', *STAGES]:
        shutil.copyfile(ROOT / (name + '.py'), dest / (name + '.py'))
    for name in ('tools', 'data', 'tests', 'docs'):
        shutil.copytree(ROOT / name, dest / name, ignore=shutil.ignore_patterns('__pycache__'))
    for name in ('README.md', 'LICENSE', 'DATA-LICENSE.md', 'requirements.txt', 'reproduce.py'):
        shutil.copyfile(ROOT / name, dest / name)
    (dest / 'results').mkdir()
    env = dict(os.environ, PYTHONUTF8='1', MPLBACKEND='Agg', OPENBLAS_NUM_THREADS='1')
    for i, stage in enumerate(STAGES, 1):
        print(f"[{i}/{len(STAGES)}] {stage}.py", flush=True)
        log = dest / (stage + '.log')
        with log.open('wb') as out:
            code = subprocess.call([sys.executable, '-B', stage + '.py'], cwd=dest,
                                   env=env, stdout=out, stderr=subprocess.STDOUT)
        if code:
            print(log.read_text(encoding='utf8', errors='replace')[-3000:], file=sys.stderr)
            raise SystemExit(f"Stopped at {stage}. See {log}")
    subprocess.run([sys.executable, '-B', '-m', 'unittest', 'discover', '-s', 'tests'],
                   cwd=dest, env=env, check=True)
    print(f"Rebuilt tables and offline viewers in {dest}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full', action='store_true', help='rebuild all standard cases in a new runs/ folder')
    parser.add_argument('--pitch-mm', type=float, choices=(.1, 1., 10.), help='ratchet tooth spacing in mm')
    parser.add_argument('--pump-efficiency', type=float, help='mechanical pump efficiency, e.g. 0.4')
    args = parser.parse_args()
    os.chdir(ROOT)
    if not __debug__:
        parser.error("Run without -O so model checks stay enabled.")
    if args.full:
        if args.pitch_mm is not None or args.pump_efficiency is not None:
            parser.error('The parameter controls apply only to the short replay.')
        full()
    else:
        efficiency = .5 if args.pump_efficiency is None else args.pump_efficiency
        if not 0 < efficiency <= 1:
            parser.error('Pump efficiency must be greater than 0 and at most 1.')
        highlights(args.pitch_mm or 1., efficiency)


if __name__ == '__main__':
    main()
