"""
Simple tool to check rel addresses aren't listed as absolute
"""

from argparse import ArgumentParser
from collections import defaultdict
from collections.abc import Iterable, Sequence
from contextlib import nullcontext
from dataclasses import dataclass
from itertools import chain
from pathlib import Path
from sys import exit, stdout
from typing import Literal, NotRequired, TypeAlias, TypedDict, cast

import yaml

try:
    from yaml import CLoader as Loader
except ImportError:
    from yaml import Loader


Symbol: TypeAlias = "DolSymbol | RelSymbol"


@dataclass
class DolSymbol:
    """Container for a symbol in a dol file"""

    addr: int
    name: str

    text: str
    pre_comments: Sequence[str]

    def __lt__(self, other: object) -> bool:
        if isinstance(other, DolSymbol):
            return self.addr < other.addr
        elif isinstance(other, RelSymbol):
            return True
        else:
            return NotImplemented

    def __str__(self) -> str:
        return hex(self.addr)


@dataclass
class RelSymbol:
    """Container for a symbol in a rel file"""

    module_id: int
    section_id: int
    offset: int
    name: str

    text: str
    pre_comments: Sequence[str]

    def _tuple(self) -> tuple[int, int, int]:
        return (self.module_id, self.section_id, self.offset)

    def __lt__(self, other: object) -> bool:
        if isinstance(other, DolSymbol):
            return False
        elif isinstance(other, RelSymbol):
            return self._tuple() < other._tuple()
        else:
            return NotImplemented

    def __str__(self) -> str:
        return f"({self.module_id}, {self.section_id}, {self.offset:x})"


def load_lst(filename: str) -> tuple[list[Symbol], list[str]]:
    """Parses an LST symbol map"""

    # Load LST
    with open(filename) as f:
        lines = f.readlines()

    # Parse lines
    symbols: list[Symbol] = []
    comments: list[str] = []
    for i, line in enumerate(lines):
        line_raw = line.rstrip("\r\n")

        # Ignore comments and whitespace
        line = line.strip()
        if line.startswith("/") or len(line) == 0:
            comments.append(line_raw)
            continue

        # Try parse
        try:
            # Dol - addr:name
            # Rel - moduleId,sectionId,offset:name
            colon_parts = [s.strip() for s in line.split(":")]
            other, name = colon_parts
            comma_parts = [s.strip() for s in other.split(',')]
            if len(comma_parts) == 1:
                addr, = comma_parts
                symbols.append(
                    DolSymbol(
                        int(addr, 16),
                        name,
                        line_raw,
                        comments
                    )
                )
                comments = []
            else:
                module_id, section_id, offset = comma_parts
                symbols.append(
                    RelSymbol(
                        int(module_id, 0),
                        int(section_id, 0),
                        int(offset, 16),
                        name,
                        line_raw,
                        comments
                    )
                )
                comments = []
        except Exception as e:  # noqa: BLE001
            raise Exception(f"Error on line {i+1}: {e}")  # noqa: TRY002

    return symbols, comments


class RelSectionDesc(TypedDict):
    offset: int
    length: int
    executable: NotRequired[bool]
    address: NotRequired[int]


class RelModuleDesc(TypedDict):
    name: str
    module_id: int
    sections: list[RelSectionDesc]
    base_address: NotRequired[int]
    bss_address: NotRequired[int]


@dataclass
class SectionInfo:
    modules: dict[int, RelModuleDesc]

    def find(self, symbol: Symbol) -> RelSectionDesc | None:
        match symbol:
            case DolSymbol(addr):
                if 0 not in self.modules:
                    return None

                for section in self.modules[0]["sections"]:
                    assert "address" in section
                    if section["address"] <= addr < section["address"] + section["length"]:
                        return section

                return None

            case RelSymbol(module_id, section_id):
                module = self.modules.get(module_id)
                if module is None:
                    return None
                if section_id > len(module["sections"]):
                    return None
                return module["sections"][section_id]

    def all_sections(self) -> Iterable[RelSectionDesc]:
        return chain(*(module["sections"] for module in self.modules.values()))

    @staticmethod
    def load(path: Path | None) -> "SectionInfo | None":
        if path is None:
            return None

        with path.open() as f:
            dat = yaml.load(f, Loader)

            for i in range(len(dat)):
                dat[i]["sections"] = [RelSectionDesc(**section) for section in dat[i]["sections"]]

            modules = {module["module_id"] : module for module in dat}
            assert len(modules) == len(dat), "Duplicated module ids"

            return SectionInfo(modules)


def check_absolute_rel_syms(symbols: Iterable[Symbol]) -> bool:
    rel_errors: list[DolSymbol] = []
    for sym in symbols:
        if isinstance(sym, DolSymbol) and sym.addr > 0x80c0_0000:
            rel_errors.append(sym)

    for sym in rel_errors:
        print(
            f"Absolute address used for rel symbol {sym.name} ({sym.addr:x})"
        )

    return len(rel_errors) > 0


def check_order_errors(symbols: Sequence[Symbol], sections: SectionInfo | None) -> bool:
    if len(symbols) == 0:
        return False

    section_positions: defaultdict[int, Symbol | None] = defaultdict(lambda: None)

    order_errors: list[tuple[Symbol, Symbol]] = []
    for sym in symbols:
        section_key: int
        if sections is not None:
            section = sections.find(sym)
            assert section is not None, f"Can't find {sym}"
            section_key = id(section)
        else:
            section_key = id(0)
        last = section_positions[section_key]

        if last is not None and sym < last:
            order_errors.append((last, sym))
            continue
        section_positions[section_key] = sym

    for (last, sym) in order_errors:
        print(f"Unsorted symbols {last} {sym}")

    return len(order_errors) > 0


def main_check(path: str, section_info: Path):
    fail = False

    sections = SectionInfo.load(section_info)

    symbols, _post_comments = load_lst(path)

    fail = check_absolute_rel_syms(symbols) or fail

    fail = check_order_errors(symbols, sections) or fail

    if fail:
        print("Invalid lst", path)
        exit(1)


def main_format(path: str, in_place: bool):
    symbols, post_comments = load_lst(path)

    with (
        Path(path).open('w') if in_place
        else nullcontext(stdout)
    ) as out:
        for symbol in sorted(symbols):
            if symbol.pre_comments:
                print('\n'.join(symbol.pre_comments), file=out)
            print(symbol.text, file=out)
        print('\n'.join(post_comments), file=out)


if __name__ == "__main__":
    parser = ArgumentParser()

    Command = Literal['check', 'format']
    subparsers = parser.add_subparsers(dest="command", required=True)

    sp_check = subparsers.add_parser('check')
    sp_check.add_argument('path')
    sp_check.add_argument('--by-sections', type=Path)

    sp_format = subparsers.add_parser('format')
    sp_format.add_argument('path')
    sp_format.add_argument('-i', '--in-place', action='store_true')

    args = parser.parse_args()

    match cast(Command, args.command):
        case 'check':
            main_check(args.path, args.by_sections)
        case 'format':
            main_format(args.path, args.in_place)
