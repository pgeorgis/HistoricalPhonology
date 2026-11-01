"""
Per-lect fingerprints, so that clients can tell which lects' reconstructions a change affects.

A lect's fingerprint covers everything its reconstruction depends on:
- the shared library sources (histphon and phonUtils) and the dataset's main module with the ancestral tree,
  as whole files, since a change there can affect any lect;
- the sound change code of the lect and all of its ancestral stages, following every function, constant, region
  and lect it references, transitively;
- the data file columns its test reads: the property columns, the columns of its ancestors and its own column.

Fingerprints are only meant to be compared between runs of the same backend version. They must not depend on
anything that varies between processes, like object addresses or the iteration order of sets, nor on anything that
changes while reconstructions run, like module-level dicts used as caches. That's why module-level data is hashed by
the source code defining it, not by its current value.
"""
import ast
import functools
import hashlib
import importlib.util
import inspect
import sys
import textwrap
import types
from pathlib import Path

from histphon.constants import CONCEPT_LABEL, MORPH_LABEL, PART_OF_SPEECH_LABEL
from histphon.reconstruction import Lect, Region
from histphon.server.paths import datasets_path, phonUtils_path, root_path, source_path
from histphon.server.utils import get_dataset_test_params
from histphon.test_reconstruction import Args, get_lects

DATASET_MODULE_PREFIX = "datasets."
LIBRARY_MODULE_PREFIXES = ("histphon", "phonUtils")
PROPERTY_COLUMNS = (CONCEPT_LABEL, PART_OF_SPEECH_LABEL, MORPH_LABEL)
DATA_SEP = ","


def get_lect_fingerprints(dataset: str, langs: list[str] | None = None) -> dict[str, str]:
    """Fingerprints of the given lects, or of all lects of the dataset."""
    tree, data_path = get_dataset_test_params(dataset)
    ancestors, tips = get_lects(Args(file=data_path, langs=langs), tree)
    shared = _shared_fingerprint(dataset)
    library_values = _library_values()
    columns, rows = _read_data(data_path)

    fingerprints = {}
    for label, lect in tips.items():
        hasher = hashlib.sha256(shared.encode())
        hasher.update(_CodeHasher(library_values).lect(lect).encode())
        column_names = [
            *(column for column in PROPERTY_COLUMNS if column in columns),
            *sorted(ancestor for ancestor, descendants in ancestors.items()
                    if label in descendants and ancestor in columns),
            label,
        ]
        indices = [columns.index(name) if name in columns else None for name in column_names]
        hasher.update("\x1f".join(column_names).encode())
        for row in rows:
            cells = (row[i] if i is not None and i < len(row) else "" for i in indices)
            hasher.update(("\x1f".join(cells) + "\x1e").encode())
        fingerprints[label] = hasher.hexdigest()
    return fingerprints


def _shared_fingerprint(dataset: str) -> str:
    # All library sources
    library_files = sorted(
        path for directory in (source_path, phonUtils_path) for path in directory.rglob("*.py")
        if "__pycache__" not in path.parts
    )
    module_path = datasets_path / dataset / f"{dataset}Reconstruction.py"
    hasher = hashlib.sha256()
    for path in [*library_files, module_path]:
        hasher.update(path.relative_to(root_path).as_posix().encode())
        hasher.update(path.read_bytes())
    return hasher.hexdigest()


def _library_values() -> set[int]:
    """
    Ids of the module-level values of the library modules. They are covered by the shared fingerprint, and some
    differ between processes (e.g. strings joined from sets), so they must not be hashed by value.
    """
    values = set()
    for name, module in list(sys.modules.items()):
        if module is not None and name.startswith(LIBRARY_MODULE_PREFIXES):
            values.update(id(value) for value in vars(module).values())
    return values


def _read_data(data_path: str) -> tuple[list[str], list[list[str]]]:
    # Same parsing as ReconstructionFile.load: one stripped line per row, split on the separator
    with open(data_path, "r", encoding="utf-8-sig") as f:
        lines = [line.strip() for line in f.readlines()]
    return lines[0].split(DATA_SEP), [line.split(DATA_SEP) for line in lines[1:]]


class _CodeHasher:
    """Hashes the code and values a lect's recipe depends on, following references transitively."""

    def __init__(self, library_values: set[int]):
        self.hasher = hashlib.sha256()
        self.seen: set[int] = set()
        self.seen_definitions: set[tuple[str, str]] = set()
        self.library_values = library_values

    def lect(self, lect: Lect) -> str:
        self.value(lect)
        return self.hasher.hexdigest()

    def update(self, *parts: object) -> None:
        for part in parts:
            self.hasher.update(str(part).encode())
            self.hasher.update(b"\x1f")

    def value(self, value: object) -> None:
        if id(value) in self.library_values and not isinstance(value, (Lect, Region)):
            # Library constants and functions: covered by the shared fingerprint (by name, not value)
            self.update("library", type(value).__name__, getattr(value, "__qualname__", ""))
            return
        if value is None or isinstance(value, (str, int, float, bool, bytes)):
            self.update(type(value).__name__, repr(value))
            return
        if isinstance(value, (list, tuple)):
            self.update("seq", len(value))
            for item in value:
                self.value(item)
            return
        if isinstance(value, (set, frozenset)):
            # Order-independent: hash each item on its own and combine the sorted digests
            self.update("set", *sorted(self.digest(item) for item in value))
            return
        if isinstance(value, dict):
            self.update("dict", *sorted(self.digest((key, item)) for key, item in value.items()))
            return
        if id(value) in self.seen:
            # Already hashed (or being hashed); a stable reference is enough
            self.update("ref", type(value).__name__, getattr(value, "name", getattr(value, "__qualname__", "")))
            return
        self.seen.add(id(value))
        if isinstance(value, Lect):
            self.lect_value(value)
        elif isinstance(value, Region):
            self.update("Region", value.name, *sorted(self.region_names(value.macroregions)))
        elif isinstance(value, functools.partial):
            self.update("partial")
            self.value(value.func)
            self.value(value.args)
            self.value(value.keywords)
        elif isinstance(value, types.FunctionType):
            self.function(value)
        elif isinstance(value, types.MethodType):
            self.value(value.__func__)
        elif isinstance(value, types.ModuleType):
            self.module(value)
        elif isinstance(value, type):
            self.class_(value)
        else:
            # An object of some other class: its class's source, or its whole module's source if unknown
            self.update("object", type(value).__module__, type(value).__qualname__)
            self.module_of(type(value).__module__)

    def digest(self, value: object) -> str:
        # Each item of an unordered collection starts from the same seen set, so its digest can't depend on
        # which of its siblings happened to be hashed first
        nested = _CodeHasher(self.library_values)
        nested.seen = set(self.seen)
        nested.seen_definitions = set(self.seen_definitions)
        nested.value(value)
        return nested.hasher.hexdigest()

    def lect_value(self, lect: Lect) -> None:
        # The recipe chains the innovations of all stages (the lect's ancestors and itself) with their regions
        self.update("Lect", lect.name, *sorted(self.region_names(lect.regions)))
        for stage in lect.stages:
            self.update("stage", stage.name, *sorted(self.region_names(stage.regions)))
            self.value(stage.innovations)
            self.value(stage.kwargs)
        if lect.macrolect is not None:
            self.update("macrolect")
            self.value(lect.macrolect)

    @staticmethod
    def region_names(regions) -> list[str]:
        return [region if isinstance(region, str) else region.name for region in regions]

    def function(self, function: types.FunctionType) -> None:
        self.update("function", function.__module__, function.__qualname__)
        if not function.__module__.startswith(DATASET_MODULE_PREFIX):
            # Library code is covered as whole files by the shared fingerprint
            return
        try:
            source = inspect.getsource(function)
        except (OSError, TypeError):
            self.module_of(function.__module__)
            return
        # The source covers default values; the names it uses (also in defaults and nested functions) lead to
        # the globals it depends on
        self.update(source)
        names = self.global_names(function.__code__) | _source_names(source)
        for name in sorted(names):
            self.global_ref(function.__module__, name)
        for cell in function.__closure__ or ():
            # Only follow code in closures; data in them comes from the code that created the function
            try:
                contents = cell.cell_contents
            except ValueError:  # empty cell
                continue
            if _is_structural(contents):
                self.value(contents)

    def global_names(self, code: types.CodeType) -> set[str]:
        names = set(code.co_names)
        for const in code.co_consts:
            if isinstance(const, types.CodeType):
                names |= self.global_names(const)
        return names

    def global_ref(self, module_name: str, name: str) -> None:
        """A global name used by dataset code: its defining source, and for code also its structure."""
        module = sys.modules.get(module_name)
        if module is None or name not in vars(module):
            return  # a local, attribute or builtin name
        value = vars(module)[name]
        if id(value) in self.library_values and not isinstance(value, (Lect, Region)):
            self.update("library", name)
            return
        self.update("global", name)
        self.definition(module_name, name)
        if _is_structural(value):
            self.value(value)

    def definition(self, module_name: str, name: str) -> None:
        """
        Hashes the top-level statements of a dataset module that bind or modify `name`, following imports to
        the defining module and the names those statements use. Data is hashed this way instead of by value,
        since values like caches change while reconstructions run.
        """
        key = (module_name, name)
        if key in self.seen_definitions:
            self.update("definition ref", module_name, name)
            return
        self.seen_definitions.add(key)
        tree = _module_ast(module_name)
        if tree is None:
            self.update("no source", module_name, name)
            return
        for statement in tree.body:
            if isinstance(statement, ast.ImportFrom):
                for alias in statement.names:
                    if (alias.asname or alias.name) == name:
                        source_module = _resolve_import(module_name, statement)
                        if source_module.startswith(DATASET_MODULE_PREFIX):
                            self.definition(source_module, alias.name)
                        else:
                            self.update("import", source_module, alias.name)
            elif _modifies(statement, name):
                self.update("statement", module_name, ast.unparse(statement))
                used_names = {node.id for node in ast.walk(statement) if isinstance(node, ast.Name)}
                for used_name in sorted(used_names - {name}):
                    self.global_ref(module_name, used_name)

    def module(self, module: types.ModuleType) -> None:
        self.update("module", module.__name__)
        self.module_of(module.__name__)

    def class_(self, cls: type) -> None:
        self.update("class", cls.__module__, cls.__qualname__)
        if cls.__module__.startswith(DATASET_MODULE_PREFIX):
            self.module_of(cls.__module__)

    def module_of(self, module_name: str) -> None:
        if not module_name.startswith(DATASET_MODULE_PREFIX):
            return
        module_file = getattr(__import__(module_name, fromlist=["_"]), "__file__", None)
        if module_file:
            self.update(Path(module_file).read_text(encoding="utf-8"))


def _is_structural(value: object) -> bool:
    """Code-like values that are hashed by their structure and source rather than by their definition alone."""
    return isinstance(value, (Lect, Region, functools.partial, types.FunctionType, types.MethodType,
                              types.ModuleType, type))


def _source_names(source: str) -> set[str]:
    try:
        tree = ast.parse(textwrap.dedent(source))
    except SyntaxError:
        return set()
    return {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}


@functools.lru_cache(maxsize=None)
def _parse_file(path: str, mtime_ns: int) -> ast.Module:
    return ast.parse(Path(path).read_text(encoding="utf-8"))


def _module_ast(module_name: str) -> ast.Module | None:
    module = sys.modules.get(module_name)
    path = getattr(module, "__file__", None)
    if not path:
        return None
    return _parse_file(path, Path(path).stat().st_mtime_ns)


def _resolve_import(module_name: str, statement: ast.ImportFrom) -> str:
    if statement.level == 0:
        return statement.module or ""
    module = sys.modules.get(module_name)
    package = module_name if hasattr(module, "__path__") else module_name.rpartition(".")[0]
    return importlib.util.resolve_name("." * statement.level + (statement.module or ""), package)


def _modifies(statement: ast.stmt, name: str) -> bool:
    """Whether a top-level statement binds `name` or modifies its value, e.g. `NAME = ...`, `NAME[k] = ...`,
    `NAME += ...` or `NAME.update(...)`. Function and class definitions are hashed via their own source."""
    def is_name(node: ast.AST) -> bool:
        # NAME itself, or NAME[...] / NAME.attr as the thing being assigned
        while isinstance(node, (ast.Subscript, ast.Attribute)):
            node = node.value
        return isinstance(node, ast.Name) and node.id == name

    if isinstance(statement, ast.Assign):
        return any(is_name(element) for target in statement.targets for element in _flatten_targets(target))
    if isinstance(statement, (ast.AnnAssign, ast.AugAssign)):
        return is_name(statement.target)
    if isinstance(statement, (ast.For, ast.AsyncFor)):
        return any(is_name(element) for element in _flatten_targets(statement.target)) \
            or any(_modifies(inner, name) for inner in statement.body + statement.orelse)
    if isinstance(statement, (ast.If, ast.With, ast.Try)):
        inner_statements = [*statement.body, *getattr(statement, "orelse", []),
                            *getattr(statement, "finalbody", []),
                            *(inner for handler in getattr(statement, "handlers", []) for inner in handler.body)]
        return any(_modifies(inner, name) for inner in inner_statements)
    if isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Call):
        function = statement.value.func
        return isinstance(function, ast.Attribute) and is_name(function.value)
    return False


def _flatten_targets(target: ast.AST) -> list[ast.AST]:
    if isinstance(target, (ast.Tuple, ast.List)):
        return [element for item in target.elts for element in _flatten_targets(item)]
    if isinstance(target, ast.Starred):
        return _flatten_targets(target.value)
    return [target]
