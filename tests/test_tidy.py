"""Finds what is left over: imports, settings and functions that nothing uses."""
import ast, glob, re
from helpers import *

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')

def sources(*folders):
    found = {}
    for folder in folders:
        for path in glob.glob(os.path.join(ROOT, folder, '*.py')):
            with open(path, encoding = 'utf-8') as file:
                found[f'{folder}/{os.path.basename(path)}'] = file.read()
    return found

class Leftovers(unittest.TestCase):
    def test_every_import_is_used(self):
        for name, text in sources('code', 'tests', 'tools').items():
            tree = ast.parse(text)
            used = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
            for node in ast.walk(tree):
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    for one in node.names:
                        self.assertTrue(one.name == '*' or (one.asname or one.name).split('.')[0] in used, (name, node.lineno, one.name))

    def test_every_setting_and_function_is_used(self):
        code = sources('code', 'tools')
        words = re.findall(r'\w+', ''.join(code.values()))
        names = re.findall(r'^([A-Z][A-Z_]+)\s*=', code['code/settings.py'], re.M)
        for text in code.values():
            names += [node.name for node in ast.walk(ast.parse(text)) if isinstance(node, ast.FunctionDef) and not node.name.startswith('__')]
        for name in names:
            self.assertGreater(words.count(name), 1, name)

if __name__ == '__main__':
    unittest.main()
