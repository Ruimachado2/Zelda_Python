"""Runs every test in a few processes at the same time.

    python tools/run_tests.py                       everything
    python tools/run_tests.py Fog Dodging           only these classes
    python tools/run_tests.py --jobs 4

It runs the same tests as  python -m unittest discover -s tests  in much less time.
"""
import argparse, io, multiprocessing, os, sys, time, unittest

os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'
FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tests')
sys.path.insert(0, FOLDER)
SLOW = ('BambooBoss', 'RandomInput', 'Magic', 'Movement', 'Power', 'PauseFreeze') # begin with these, so none is left for the end

def classes(suite):
    """How many tests each class has, by its full name."""
    found = {}
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            for name, count in classes(test).items():
                found[name] = found.get(name, 0) + count
        else:
            name = test.id().rsplit('.', 1)[0]
            found[name] = found.get(name, 0) + 1
    return found

def run(name):
    output = io.StringIO()
    result = unittest.TextTestRunner(output).run(unittest.defaultTestLoader.loadTestsFromName(name))
    return result.testsRun, '' if result.wasSuccessful() else output.getvalue()

def main():
    parser = argparse.ArgumentParser(description = __doc__, formatter_class = argparse.RawDescriptionHelpFormatter)
    parser.add_argument('classes', nargs = '*', help = 'names of test classes; all if left out')
    parser.add_argument('--jobs', type = int, default = max(2, min(8, (os.cpu_count() or 2) * 2 // 3)), help = 'processes at the same time')
    args = parser.parse_args()
    start = time.time()
    short = lambda name: name.split('.')[-1]
    found = {name: count for name, count in classes(unittest.defaultTestLoader.discover(FOLDER)).items() if not args.classes or short(name) in args.classes}
    missing = set(args.classes) - {short(name) for name in found}
    if missing or not found:
        parser.error('no such test class: ' + ', '.join(sorted(missing)))
    order = sorted(found, key = lambda name: short(name) not in SLOW)
    ran, failures = 0, 0
    with multiprocessing.Pool(min(args.jobs, len(order))) as pool:
        for count, output in pool.imap_unordered(run, order):
            ran += count
            if output:
                failures += 1
                print(output)
    failed = failures or ran != sum(found.values()) # tests that never ran must not look like success
    print(f'{ran} of {sum(found.values())} tests ran in {time.time() - start:.0f} s: {"FAILED" if failed else "all passed"}')
    sys.exit(bool(failed))

if __name__ == '__main__':
    main()
