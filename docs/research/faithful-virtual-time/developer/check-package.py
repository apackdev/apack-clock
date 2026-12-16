"""Run the timeout and retry examples offline using a local apack-clock Git checkout."""
import argparse
from io import BytesIO
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
REVISION = '47c192152f040a6dedfd7d94dd865e4c47903510'
CONSUMER = 'docs/technical-report/experiments/experiment-c/consumer.ts'


def check(repo, work, as_json, timeout_json):
    env = dict(os.environ, GIT_NO_LAZY_FETCH='1', npm_config_offline='true',
               npm_config_cache=str(work / 'cache'), npm_config_update_notifier='false')
    env.pop('NODE_PATH', None)

    def run(cwd, *command):
        return subprocess.check_output(command, cwd=cwd, env=env)

    build = work / 'build'
    demo = work / 'demo'
    demo.mkdir()
    deps = repo / 'node_modules'
    compiler = deps / 'typescript/bin/tsc'
    if not compiler.is_file() or not (deps / '@types/node').is_dir():
        raise SystemExit(f'Need TypeScript and @types/node in {deps}. Check --repo.')

    # Export the pinned sources without modifying the checkout or using its dist/.
    archive = run(repo, 'git', 'archive', '--format=zip', REVISION, 'src', 'package.json',
                  'tsconfig.json', 'tsconfig.build.json', 'README.md', 'docs/temporal-contract.md',
                  'LICENSE-APACHE', 'LICENSE-MIT', CONSUMER)
    with ZipFile(BytesIO(archive)) as source:
        source.extractall(build)
    run(build, 'node', compiler, '-p', 'tsconfig.build.json', '--typeRoots', deps / '@types')
    package, = json.loads(run(build, 'npm', 'pack', '--offline', '--ignore-scripts', '--json'))
    if package['name'] != '@apackdev/clock':
        raise SystemExit('Unexpected package name in pinned revision.')
    (demo / 'package.json').write_text('{"private":true,"type":"module"}')
    run(demo, 'npm', 'install', '--offline', '--ignore-scripts', '--no-audit', '--no-fund',
        build / package['filename'])
    # The report's consumer has type-only imports. Node 24 strips those types
    # when loading the unmodified source next to the JavaScript example.
    shutil.copyfile(build / CONSUMER, demo / 'consumer.ts')
    shutil.copyfile(HERE / 'timeout.mjs', demo / 'timeout.mjs')
    timeout_output = run(demo, 'node', 'timeout.mjs', '--with-controls').decode()
    schedules = json.loads(timeout_output)
    timeouts = schedules['results']
    if timeouts != json.loads((HERE / 'src/timeouts.json').read_text()):
        raise SystemExit(f'Unexpected timeout results at {REVISION}\n{timeout_output}')

    shutil.copyfile(HERE / 'slots.mjs', demo / 'slots.mjs')
    slots = run(demo, 'node', 'slots.mjs').decode()
    evidence = (HERE / 'evidence/run.txt').read_text().splitlines()
    first = evidence.index('edition-49/companion/retry.mjs') + 1
    stop = evidence.index('edition-49/companion/partition.mjs', first)
    if slots.splitlines() != evidence[first:stop]:
        raise SystemExit(f'Unexpected three-slot results at {REVISION}\n{slots}')

    if timeout_json:
        print(json.dumps(timeouts, indent=2))
        return
    if not as_json:
        print('Experiment C · default, deadline and experimental exact agree')
        for title, rows in [('Opening schedules', timeouts), ('Editorial controls', schedules['controls'])]:
            print(title)
            for mode, result in rows.items():
                decision = 'accept' if result['accepted'] else 'refuse'
                print(f"{mode:12} {result['trace']}")
                print(f"             Attempt {result['attempt']}, age at delivery {result['age']} ms, "
                      f"strict application rule: {decision}\n")
        print('Three-slot calendars · matched evidence/run.txt')
        print(slots)

    shutil.copyfile(HERE / 'retry.mjs', demo / 'retry.mjs')
    output = run(demo, 'node', 'retry.mjs', '--json').decode()
    masks = ['00', '10', '01', '11']
    expected = {
        'split': dict(zip(masks, ['-/-', 'R/-', '-/R', 'R/W'])),
        'cached': dict(zip(masks, ['-/-', 'W/-', '-/W', 'W/-'])),
        'early': dict(zip(masks, ['-/-', 'R/-', 'R/-', 'RW/-'])),
        'cachedEarly': dict(zip(masks, ['-/-', 'W/-', 'W/-', 'WR/-'])),
        'send': {pair: {mask: pair == '00' and mask != '00' for mask in masks}
                 for pair in ['00', '03', '30', '33']},
    }
    if json.loads(output) != expected:
        raise SystemExit(f'Unexpected retry results at {REVISION}\n{output}')
    if as_json:
        print(output, end='')
    else:
        print(run(demo, 'node', 'retry.mjs').decode(), end='')
        print(f'\nVerified 16 traces and 16 paired send decisions per profile at {REVISION}.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True, help='Path to the local apack-clock Git checkout.')
    output = parser.add_mutually_exclusive_group()
    output.add_argument('--json', action='store_true', help='Print only the checked retry JSON.')
    output.add_argument('--timeout-json', action='store_true', help='Print only the checked timeout JSON.')
    args = parser.parse_args()
    with TemporaryDirectory() as temp:
        check(args.repo.resolve(), Path(temp), args.json, args.timeout_json)
