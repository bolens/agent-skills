"""Keep required native workflows present on every PR and their selection honest."""
from pathlib import Path
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / '.woodpecker'
REQUIRED_ON_EVERY_PR = ['portable', 'repository', 'archify', 'devenv']


def load(name):
    return yaml.safe_load((WORKFLOWS / f'{name}.yml').read_text())


def events(rule):
    value = rule['event']
    return set(value if isinstance(value, list) else [value])


class NativeSelection(unittest.TestCase):
    def test_no_hosted_validation_workflows_remain(self):
        hosted = {path.name for path in (ROOT / '.github/workflows').glob('*.yml')}
        self.assertEqual(hosted, {'auto-assign.yml', 'spec-kit.yml'})

    def test_required_workflows_always_exist_on_pull_requests(self):
        # A path filter at workflow level would leave a required status missing.
        for name in REQUIRED_ON_EVERY_PR:
            with self.subTest(workflow=name):
                rules = load(name)['when']
                pr_rules = [rule for rule in rules if 'pull_request' in events(rule)]
                self.assertEqual(len(pr_rules), 1)
                self.assertNotIn('path', pr_rules[0])
                self.assertTrue(any(
                    'push' in events(rule) and rule.get('branch') == 'main' for rule in rules
                ))

    def test_selected_steps_run_fully_outside_pull_requests(self):
        for name, steps in {'archify': ['verify', 'browser-integration'],
                            'devenv': ['devenv-test', 'devcontainer-image']}.items():
            workflow = {step['name']: step for step in load(name)['steps']}
            self.assertNotIn('when', workflow['select'])
            for step in steps:
                with self.subTest(workflow=name, step=step):
                    rules = workflow[step]['when']
                    pr = next(rule for rule in rules if 'pull_request' in events(rule))
                    self.assertTrue(pr['path']['include'])
                    unconditional = [rule for rule in rules if 'pull_request' not in events(rule)]
                    self.assertEqual(len(unconditional), 1)
                    self.assertEqual(events(unconditional[0]), {'push', 'manual', 'cron'})
                    self.assertNotIn('path', unconditional[0])

    def test_archify_selection_covers_its_inputs(self):
        steps = {step['name']: step for step in load('archify')['steps']}
        paths = next(rule for rule in steps['verify']['when']
                     if 'pull_request' in events(rule))['path']['include']
        for required in ['skills/archify/**', 'scripts/test_archify.py',
                         'UPSTREAMS.json', '.woodpecker/archify.yml']:
            self.assertIn(required, paths)
        self.assertEqual(load('archify')['depends_on'], ['portable'])

    def test_weekly_cron_covers_scheduled_workloads(self):
        for name in ['portable', 'archify', 'devenv', 'macos', 'upstream-audit']:
            with self.subTest(workflow=name):
                self.assertTrue(any('cron' in events(rule) for rule in load(name)['when']))


if __name__ == '__main__':
    unittest.main()
