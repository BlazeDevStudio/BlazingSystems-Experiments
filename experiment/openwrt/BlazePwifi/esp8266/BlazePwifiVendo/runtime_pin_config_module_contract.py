#!/usr/bin/env python3
"""Keep runtime GPIO source checks, host harnesses and mutation suites separate.

This is a structural regression guard, not a firmware or hardware test.
"""
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RUNNER = ROOT / "runtime_pin_config_lab.py"
SOURCE_CONTRACT = ROOT / "runtime_pin_config_source_contract.py"
HOST_HARNESS = ROOT / "runtime_pin_config_host_harness.py"
MUTATION_SUITE = ROOT / "runtime_pin_config_mutations.py"

EXPECTED_FUNCTIONS = {
    "runner": {"main"},
    "source_contract": {"require", "assert_source_contract"},
    "host_harness": {"harness", "configure_harness", "compile_and_run"},
    "mutation_suite": {"expect_rejected", "verify_board"},
}


def functions(source: str, label: str) -> set[str]:
    tree = ast.parse(source, filename=label)
    return {
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }


def imports_from(source: str, label: str, module: str) -> set[str]:
    tree = ast.parse(source, filename=label)
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == module:
            names.update(alias.name for alias in node.names)
    return names


def imported_modules(source: str, label: str) -> set[str]:
    tree = ast.parse(source, filename=label)
    return {
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.Import)
        for alias in node.names
    }


def uses_unbounded_execution_api(source: str, label: str) -> bool:
    """Reject dynamic evaluation and process APIs outside the bounded runner."""
    tree = ast.parse(source, filename=label)
    forbidden_execution_roots = {
        "builtins",
        "importlib",
        "os",
        "sys",
        "multiprocessing",
        "pty",
        "asyncio",
        "ctypes",
        "concurrent",
        # The built-in POSIX module exposes system/fork/exec outside os.
        "posix",
        # CPython's low-level fork/exec primitive bypasses subprocess imports.
        "_posixsubprocess",
        # runpy and code can execute arbitrary module/interactive source without eval/exec calls at the harness site.
        "runpy",
        "code",
    }
    dynamic_call_names = {
        "__import__",
        "eval",
        "exec",
        "compile",
        "getattr",
        "globals",
        "locals",
        "vars",
    }
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            if any(
                alias.name.split(".", 1)[0] in forbidden_execution_roots
                for alias in node.names
            ):
                return True
        elif isinstance(node, ast.ImportFrom):
            if (
                node.module
                and node.module.split(".", 1)[0] in forbidden_execution_roots
            ):
                return True
        elif isinstance(node, ast.Name) and node.id == "__builtins__":
            return True
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr)):
            # Reject alias creation outright; this is simpler and safer than
            # attempting incomplete interprocedural alias resolution.
            if isinstance(node.value, ast.Name) and node.value.id in dynamic_call_names:
                return True
        elif isinstance(node, ast.Call):
            function = node.func
            if isinstance(function, ast.Name) and function.id in dynamic_call_names:
                return True
            if isinstance(function, ast.Attribute) and function.attr in {"__import__", "import_module"}:
                return True
    return False


def validate_boundary(
    runner: str,
    source_contract: str,
    host_harness: str,
    mutation_suite: str,
) -> None:
    actual = {
        "runner": functions(runner, "runtime_pin_config_lab.py"),
        "source_contract": functions(source_contract, "runtime_pin_config_source_contract.py"),
        "host_harness": functions(host_harness, "runtime_pin_config_host_harness.py"),
        "mutation_suite": functions(mutation_suite, "runtime_pin_config_mutations.py"),
    }
    if actual != EXPECTED_FUNCTIONS:
        raise AssertionError(f"runtime GPIO function ownership changed: {actual!r}")

    if runner.count('if __name__ == "__main__":') != 1 or runner.count("    main()") != 1:
        raise AssertionError("CLI runner must invoke main() exactly once")

    if imports_from(runner, "runtime_pin_config_lab.py", "runtime_pin_config_mutations") != {
        "verify_board"
    }:
        raise AssertionError("CLI runner must delegate board verification to the mutation suite")
    if imports_from(mutation_suite, "runtime_pin_config_mutations.py", "runtime_pin_config_source_contract") != {
        "assert_source_contract",
        "require",
    }:
        raise AssertionError("mutation suite must import source checks from their owning module")
    if imports_from(mutation_suite, "runtime_pin_config_mutations.py", "runtime_pin_config_host_harness") != {
        "harness",
        "configure_harness",
        "compile_and_run",
    }:
        raise AssertionError("mutation suite must import compiled harness helpers from their owning module")
    if imports_from(source_contract, "runtime_pin_config_source_contract.py", "firmware_source_extract") != {
        "extract_braced",
        "extract_function",
        "mask_non_code",
    }:
        raise AssertionError("source-contract module must retain the shared source extractor dependency")
    if imports_from(mutation_suite, "runtime_pin_config_mutations.py", "firmware_source_extract") != {
        "extract_braced",
        "extract_function",
    }:
        raise AssertionError("mutation suite must use the shared source extractor directly")

    if imports_from(host_harness, "runtime_pin_config_host_harness.py", "firmware_lab_process") != {
        "COMPILE_TIMEOUT_SECONDS",
        "HARNESS_TIMEOUT_SECONDS",
        "run_with_timeout",
    }:
        raise AssertionError("host harness must use the shared bounded process runner")
    if "subprocess" in imported_modules(host_harness, "runtime_pin_config_host_harness.py") or \
       imports_from(host_harness, "runtime_pin_config_host_harness.py", "subprocess") or \
       "subprocess.run(" in host_harness:
        raise AssertionError("host harness must not bypass bounded process-tree execution")
    if uses_unbounded_execution_api(host_harness, "runtime_pin_config_host_harness.py"):
        raise AssertionError("host harness must not use dynamic import/evaluation or unbounded process APIs outside the bounded process-tree runner")


def expect_rejected(
    label: str,
    runner: str,
    source_contract: str,
    host_harness: str,
    mutation_suite: str,
) -> None:
    try:
        validate_boundary(runner, source_contract, host_harness, mutation_suite)
    except (AssertionError, SyntaxError):
        print(f"RUNTIME_GPIO_MODULE_MUTATION_REJECTED {label}")
        return
    raise AssertionError(f"unsafe module-boundary mutation was accepted: {label}")


def main() -> int:
    paths = {
        "runner": RUNNER,
        "source_contract": SOURCE_CONTRACT,
        "host_harness": HOST_HARNESS,
        "mutation_suite": MUTATION_SUITE,
    }
    missing = [label for label, path in paths.items() if not path.is_file()]
    if missing:
        raise AssertionError(f"runtime GPIO lab modules missing: {', '.join(missing)}")

    sources = {
        label: path.read_text(encoding="utf-8")
        for label, path in paths.items()
    }
    runner = sources["runner"]
    source_contract = sources["source_contract"]
    host_harness = sources["host_harness"]
    mutation_suite = sources["mutation_suite"]
    validate_boundary(runner, source_contract, host_harness, mutation_suite)

    runner_import = "from runtime_pin_config_mutations import verify_board\n"
    if runner_import not in runner:
        raise AssertionError("CLI mutation anchor is missing")

    bounded_runner_import = (
        "from firmware_lab_process import (\n"
        "    COMPILE_TIMEOUT_SECONDS,\n"
        "    HARNESS_TIMEOUT_SECONDS,\n"
        "    run_with_timeout,\n"
        ")\n"
    )
    if bounded_runner_import not in host_harness:
        raise AssertionError("bounded process-runner mutation anchor is missing")
    unbounded_host = host_harness.replace(
        bounded_runner_import, "import subprocess\n", 1
    ).replace("run_with_timeout(", "subprocess.run(", 1)

    compile_anchor = "def compile_and_run(code: str, expect_success: bool, label: str) -> None:"
    if compile_anchor not in host_harness:
        raise AssertionError("host harness compile function anchor missing")
    nested_from_import_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    from subprocess import Popen as launch\n"
        + "    launch(['true'])",
        1,
    )
    nested_module_import_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    import subprocess as process_api\n"
        + "    process_api.Popen(['true'])",
        1,
    )
    if nested_from_import_host == host_harness or nested_module_import_host == host_harness:
        raise AssertionError("nested subprocess import mutation did not apply")

    dynamic_builtin_import_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    __import__('subprocess').Popen(['true'])",
        1,
    )
    dynamic_importlib_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    import importlib as import_api\n"
        + "    import_api.import_module('subprocess').Popen(['true'])",
        1,
    )
    dynamic_importlib_alias_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    from importlib import import_module as load_module\n"
        + "    load_module('subprocess').Popen(['true'])",
        1,
    )
    dynamic_builtins_alias_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    import builtins as builtins_api\n"
        + "    builtins_api.__import__('subprocess').Popen(['true'])",
        1,
    )
    dynamic_getattr_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    getattr(__builtins__, '__import__')('subprocess').Popen(['true'])",
        1,
    )
    dynamic_eval_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    eval(\"__import__('subprocess').Popen(['true'])\")",
        1,
    )
    dynamic_exec_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    exec(\"import subprocess; subprocess.Popen(['true'])\")",
        1,
    )
    dynamic_compile_exec_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    exec(compile(\"import subprocess; subprocess.Popen(['true'])\", '<lab>', 'exec'))",
        1,
    )
    dynamic_exec_alias_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    launch_code = exec\n"
        + "    launch_code(\"import subprocess; subprocess.Popen(['true'])\")",
        1,
    )
    dynamic_getattr_alias_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    lookup = getattr\n"
        + "    lookup(__builtins__, '__import__')('subprocess').Popen(['true'])",
        1,
    )
    dynamic_builtins_subscript_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    __builtins__['__import__']('subprocess').Popen(['true'])",
        1,
    )
    dynamic_globals_subscript_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    globals()['__builtins__']['__import__']('subprocess').Popen(['true'])",
        1,
    )
    dynamic_exec_chain_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    first_launch = exec\n"
        + "    second_launch = first_launch\n"
        + "    second_launch(\"import subprocess; subprocess.Popen(['true'])\")",
        1,
    )
    dynamic_exec_reverse_chain_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    launch_code = first_alias\n"
        + "    first_alias = second_alias\n"
        + "    second_alias = third_alias\n"
        + "    third_alias = fourth_alias\n"
        + "    fourth_alias = fifth_alias\n"
        + "    fifth_alias = exec\n"
        + "    launch_code(\"import subprocess; subprocess.Popen(['true'])\")",
        1,
    )

    unbounded_os_system_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    import os as process_api\n"
        + "    process_api.system('true')",
        1,
    )
    unbounded_os_popen_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    from os import popen as launch\n"
        + "    launch('true')",
        1,
    )
    unbounded_os_spawn_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    import os as process_api\n"
        + "    process_api.spawnv(process_api.P_WAIT, '/bin/true', ['true'])",
        1,
    )
    unbounded_sys_modules_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    import sys as runtime_api\n"
        + "    runtime_api.modules['subprocess'].Popen(['true'])",
        1,
    )
    unbounded_multiprocessing_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    import multiprocessing as process_api\n"
        + "    process_api.Process(target=lambda: None).start()",
        1,
    )
    unbounded_pty_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    import pty as process_api\n"
        + "    process_api.spawn(['true'])",
        1,
    )
    unbounded_asyncio_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    import asyncio as process_api\n"
        + "    process_api.create_subprocess_exec('true')",
        1,
    )
    unbounded_ctypes_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    import ctypes as native_api\n"
        + "    native_api.CDLL(None).system('true')",
        1,
    )
    unbounded_concurrent_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    import concurrent.futures as process_api\n"
        + "    process_api.ProcessPoolExecutor().submit(lambda: None)",
        1,
    )

    unbounded_posix_system_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    import posix as process_api\n"
        + "    process_api.system('true')",
        1,
    )
    unbounded_posix_fork_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    from posix import fork as spawn\n"
        + "    spawn()",
        1,
    )
    unbounded_posix_subprocess_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    import _posixsubprocess as native_api\n"
        + "    native_api.fork_exec(...)",
        1,
    )

    unbounded_runpy_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    import runpy as runtime_api\n"
        + "    runtime_api.run_module('fixture_module')",
        1,
    )
    unbounded_code_host = host_harness.replace(
        compile_anchor,
        compile_anchor
        + "\n    import code as runtime_api\n"
        + "    runtime_api.InteractiveInterpreter().runsource(\"import subprocess; subprocess.Popen(['true'])\")",
        1,
    )

    dynamic_hosts = (
        dynamic_builtin_import_host,
        dynamic_importlib_host,
        dynamic_importlib_alias_host,
        dynamic_builtins_alias_host,
        dynamic_getattr_host,
        dynamic_eval_host,
        dynamic_exec_host,
        dynamic_compile_exec_host,
        dynamic_exec_alias_host,
        dynamic_getattr_alias_host,
        dynamic_builtins_subscript_host,
        dynamic_globals_subscript_host,
        dynamic_exec_chain_host,
        dynamic_exec_reverse_chain_host,
        unbounded_os_system_host,
        unbounded_os_popen_host,
        unbounded_os_spawn_host,
        unbounded_sys_modules_host,
        unbounded_multiprocessing_host,
        unbounded_pty_host,
        unbounded_asyncio_host,
        unbounded_ctypes_host,
        unbounded_concurrent_host,
        unbounded_posix_system_host,
        unbounded_posix_fork_host,
        unbounded_posix_subprocess_host,
        unbounded_runpy_host,
        unbounded_code_host,
    )
    if any(mutated == host_harness for mutated in dynamic_hosts):
        raise AssertionError("dynamic-import mutation fixture did not apply")
    mutations = (
        (
            "runner-skips-mutation-suite-import",
            runner.replace(runner_import, "", 1),
            source_contract,
            host_harness,
            mutation_suite,
        ),
        (
            "runner-inlines-source-contract",
            runner + "\n\ndef assert_source_contract(source, header, board):\n    pass\n",
            source_contract,
            host_harness,
            mutation_suite,
        ),
        (
            "runner-inlines-host-harness",
            runner + "\n\ndef harness(parse_fn, valid_fn, board):\n    return ''\n",
            source_contract,
            host_harness,
            mutation_suite,
        ),
        (
            "source-contract-absorbs-host-harness",
            runner,
            source_contract + "\n\ndef harness(parse_fn, valid_fn, board):\n    return ''\n",
            host_harness,
            mutation_suite,
        ),
        (
            "host-harness-absorbs-source-check",
            runner,
            source_contract,
            host_harness + "\n\ndef assert_source_contract(source, header, board):\n    pass\n",
            mutation_suite,
        ),
        (
            "host-harness-bypasses-bounded-process-runner",
            runner,
            source_contract,
            unbounded_host,
            mutation_suite,
        ),
        (
            "host-harness-function-local-subprocess-import",
            runner,
            source_contract,
            nested_from_import_host,
            mutation_suite,
        ),
        (
            "host-harness-function-local-subprocess-module-alias",
            runner,
            source_contract,
            nested_module_import_host,
            mutation_suite,
        ),
        (
            "host-harness-dynamic-builtin-import",
            runner,
            source_contract,
            dynamic_builtin_import_host,
            mutation_suite,
        ),
        (
            "host-harness-dynamic-importlib-module",
            runner,
            source_contract,
            dynamic_importlib_host,
            mutation_suite,
        ),
        (
            "host-harness-dynamic-importlib-alias",
            runner,
            source_contract,
            dynamic_importlib_alias_host,
            mutation_suite,
        ),
        (
            "host-harness-dynamic-builtin-alias",
            runner,
            source_contract,
            dynamic_builtins_alias_host,
            mutation_suite,
        ),
        (
            "host-harness-dynamic-getattr-import",
            runner,
            source_contract,
            dynamic_getattr_host,
            mutation_suite,
        ),
        (
            "host-harness-dynamic-eval-import",
            runner,
            source_contract,
            dynamic_eval_host,
            mutation_suite,
        ),
        (
            "host-harness-dynamic-exec-import",
            runner,
            source_contract,
            dynamic_exec_host,
            mutation_suite,
        ),
        (
            "host-harness-dynamic-compile-exec-import",
            runner,
            source_contract,
            dynamic_compile_exec_host,
            mutation_suite,
        ),
        (
            "host-harness-aliased-dynamic-exec",
            runner,
            source_contract,
            dynamic_exec_alias_host,
            mutation_suite,
        ),
        (
            "host-harness-aliased-dynamic-getattr",
            runner,
            source_contract,
            dynamic_getattr_alias_host,
            mutation_suite,
        ),
        (
            "host-harness-builtin-table-import",
            runner,
            source_contract,
            dynamic_builtins_subscript_host,
            mutation_suite,
        ),
        (
            "host-harness-globals-builtin-table-import",
            runner,
            source_contract,
            dynamic_globals_subscript_host,
            mutation_suite,
        ),
        (
            "host-harness-chained-dynamic-exec-alias",
            runner,
            source_contract,
            dynamic_exec_chain_host,
            mutation_suite,
        ),
        (
            "host-harness-reverse-chained-dynamic-exec-alias",
            runner,
            source_contract,
            dynamic_exec_reverse_chain_host,
            mutation_suite,
        ),
        (
            "mutation-suite-inlines-compiler",
            runner,
            source_contract,
            host_harness,
            mutation_suite + "\n\ndef compile_and_run(code, expect_success, label):\n    pass\n",
        ),
        (
            "runner-duplicates-main-guard",
            runner + "\nif __name__ == \"__main__\":\n    main()\n",
            source_contract,
            host_harness,
            mutation_suite,
        ),

        (
            "host-harness-os-system-process-launch",
            runner,
            source_contract,
            unbounded_os_system_host,
            mutation_suite,
        ),
        (
            "host-harness-os-popen-process-launch",
            runner,
            source_contract,
            unbounded_os_popen_host,
            mutation_suite,
        ),
        (
            "host-harness-os-spawn-process-launch",
            runner,
            source_contract,
            unbounded_os_spawn_host,
            mutation_suite,
        ),
        (
            "host-harness-sys-modules-subprocess-lookup",
            runner,
            source_contract,
            unbounded_sys_modules_host,
            mutation_suite,
        ),
        (
            "host-harness-multiprocessing-process-launch",
            runner,
            source_contract,
            unbounded_multiprocessing_host,
            mutation_suite,
        ),
        (
            "host-harness-pty-process-launch",
            runner,
            source_contract,
            unbounded_pty_host,
            mutation_suite,
        ),
        (
            "host-harness-asyncio-subprocess-launch",
            runner,
            source_contract,
            unbounded_asyncio_host,
            mutation_suite,
        ),
        (
            "host-harness-ctypes-native-process-launch",
            runner,
            source_contract,
            unbounded_ctypes_host,
            mutation_suite,
        ),
        (
            "host-harness-concurrent-process-pool-launch",
            runner,
            source_contract,
            unbounded_concurrent_host,
            mutation_suite,
        ),
        (
            "host-harness-posix-system-process-launch",
            runner,
            source_contract,
            unbounded_posix_system_host,
            mutation_suite,
        ),
        (
            "host-harness-posix-fork-process-launch",
            runner,
            source_contract,
            unbounded_posix_fork_host,
            mutation_suite,
        ),
        (
            "host-harness-posixsubprocess-native-launch",
            runner,
            source_contract,
            unbounded_posix_subprocess_host,
            mutation_suite,
        ),
        (
            "host-harness-runpy-dynamic-module-execution",
            runner,
            source_contract,
            unbounded_runpy_host,
            mutation_suite,
        ),
        (
            "host-harness-code-interpreter-execution",
            runner,
            source_contract,
            unbounded_code_host,
            mutation_suite,
        ),
    )
    for label, mutated_runner, mutated_source, mutated_host, mutated_mutations in mutations:
        expect_rejected(label, mutated_runner, mutated_source, mutated_host, mutated_mutations)

    print("RUNTIME_GPIO_MODULE_BOUNDARY_PASS source=1 harness=1 mutations=1 runner=thin")
    print(f"RUNTIME_GPIO_MODULE_FAILURE_INJECTION_REJECTED cases={len(mutations)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
