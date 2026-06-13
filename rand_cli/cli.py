"""
CLI entry point for `rand` — the random data generator tool.

Uses argparse for a clean, discoverable CLI interface.
"""

import argparse
import sys
import json

from . import __version__
from . import generators as gen


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser with all subcommands."""
    parser = argparse.ArgumentParser(
        prog="rand",
        description="Generate random data — passwords, UUIDs, integers, strings, and more.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  rand password 16
  rand uuid
  rand int 1 100 --count 5
  rand string --length 32
  rand lorem --paragraphs 3
  rand color
  rand mac
  rand choice apple banana cherry
  rand shuffle foo bar baz
  rand token 32 --url
  rand hex --bytes 8 --separator ':'
        """,
    )

    parser.add_argument(
        "--version", action="version",
        version=f"rand {__version__}",
    )
    parser.add_argument(
        "--json", action="store_true", default=False,
        dest="output_json",
        help="Output results as JSON array",
    )

    sub = parser.add_subparsers(dest="command", required=True,
                                help="Sub-command to run")

    # ── password ──
    p_password = sub.add_parser("password", help="Generate a random password")
    p_password.add_argument("length", nargs="?", type=int, default=20,
                            help="Password length (default: 20)")
    p_password.add_argument("--no-symbols", action="store_true",
                            help="Exclude symbols")
    p_password.add_argument("--no-numbers", action="store_true",
                            help="Exclude numbers")
    p_password.add_argument("--no-uppercase", action="store_true",
                            help="Exclude uppercase letters")
    p_password.add_argument("--no-lowercase", action="store_true",
                            help="Exclude lowercase letters")
    p_password.add_argument("--count", type=int, default=1,
                            help="Number of passwords to generate")

    # ── uuid ──
    p_uuid = sub.add_parser("uuid", help="Generate a UUID")
    p_uuid.add_argument("--version", type=int, default=4, choices=[1, 3, 4, 5],
                        help="UUID version (default: 4)")
    p_uuid.add_argument("--uppercase", action="store_true",
                        help="Output uppercase hex")
    p_uuid.add_argument("--count", type=int, default=1,
                        help="Number of UUIDs to generate")

    # ── int ──
    p_int = sub.add_parser("int", help="Generate random integer(s)")
    p_int.add_argument("min", nargs="?", type=int, default=0,
                       help="Minimum value (default: 0)")
    p_int.add_argument("max", nargs="?", type=int, default=100,
                       help="Maximum value (default: 100)")
    p_int.add_argument("--count", type=int, default=1,
                       help="Number of integers to generate")
    p_int.add_argument("--unique", action="store_true",
                       help="Each value must be unique")

    # ── float ──
    p_float = sub.add_parser("float", help="Generate random float(s)")
    p_float.add_argument("min", nargs="?", type=float, default=0.0,
                         help="Minimum value (default: 0.0)")
    p_float.add_argument("max", nargs="?", type=float, default=1.0,
                         help="Maximum value (default: 1.0)")
    p_float.add_argument("--count", type=int, default=1,
                         help="Number of floats to generate")
    p_float.add_argument("--decimals", type=int, default=None,
                         help="Round to N decimal places")

    # ── string ──
    p_str = sub.add_parser("string", help="Generate random string(s)")
    p_str.add_argument("--length", type=int, default=16,
                       help="String length (default: 16)")
    p_str.add_argument("--charset", type=str, default="alphanumeric",
                       help=("Character set to use: alphanumeric, alpha, "
                             "numeric, hex, base64, printable, ascii, "
                             "or a custom string"))
    p_str.add_argument("--count", type=int, default=1,
                       help="Number of strings to generate")

    # ── lorem ──
    p_lorem = sub.add_parser("lorem", help="Generate lorem ipsum text")
    p_lorem.add_argument("--paragraphs", type=int, default=None,
                         help="Number of paragraphs")
    p_lorem.add_argument("--words", type=int, default=None,
                         help="Number of words (overrides --paragraphs)")
    p_lorem.add_argument("--sentences", type=int, default=None,
                         help="Number of sentences (overrides --paragraphs)")

    # ── hex ──
    p_hex = sub.add_parser("hex", help="Generate random hex string")
    p_hex.add_argument("--bytes", type=int, default=16, dest="bytes_count",
                       help="Number of random bytes (default: 16)")
    p_hex.add_argument("--separator", type=str, default="",
                       help="Byte separator (e.g., ':' for xx:xx format)")
    p_hex.add_argument("--uppercase", action="store_true",
                       help="Output uppercase hex")
    p_hex.add_argument("--count", type=int, default=1,
                       help="Number of hex strings to generate")

    # ── choice ──
    p_choice = sub.add_parser("choice", help="Pick random item(s) from a list")
    p_choice.add_argument("items", nargs="+",
                          help="Items to choose from")
    p_choice.add_argument("--count", type=int, default=1,
                          help="Number of items to pick")
    p_choice.add_argument("--unique", action="store_true",
                          help="Each pick must be unique")

    # ── shuffle ──
    p_shuffle = sub.add_parser("shuffle", help="Shuffle items")
    p_shuffle.add_argument("items", nargs="+", help="Items to shuffle")

    # ── mac ──
    p_mac = sub.add_parser("mac", help="Generate a random MAC address")
    p_mac.add_argument("--format", type=str, default="linux",
                       choices=["linux", "cisco", "windows", "freebsd"],
                       help="Output format (default: linux)")
    p_mac.add_argument("--count", type=int, default=1,
                       help="Number of MAC addresses to generate")

    # ── color ──
    p_color = sub.add_parser("color", help="Generate a random color")
    p_color.add_argument("--format", type=str, default="hex",
                         choices=["hex", "rgb", "hsl"],
                         help="Output format (default: hex)")
    p_color.add_argument("--count", type=int, default=1,
                         help="Number of colors to generate")

    # ── token ──
    p_token = sub.add_parser("token", help="Generate a cryptographically secure token")
    p_token.add_argument("bytes", nargs="?", type=int, default=32,
                         help="Number of random bytes (default: 32)")
    p_token.add_argument("--url", action="store_true",
                         help="Use URL-safe base64 encoding")
    p_token.add_argument("--count", type=int, default=1,
                         help="Number of tokens to generate")

    return parser


def run(args: argparse.Namespace) -> int:
    """Execute the requested sub-command."""
    result = None

    if args.command == "password":
        results = [
            gen.password(args.length, 
                         no_symbols=args.no_symbols,
                         no_numbers=args.no_numbers,
                         no_uppercase=args.no_uppercase,
                         no_lowercase=args.no_lowercase)
            for _ in range(args.count)
        ]
        result = results if args.count > 1 else results[0]

    elif args.command == "uuid":
        results = [
            gen.generate_uuid(args.version, uppercase=args.uppercase)
            for _ in range(args.count)
        ]
        result = results if args.count > 1 else results[0]

    elif args.command == "int":
        r = gen.random_int(args.min, args.max, count=args.count, unique=args.unique)
        result = r if args.count > 1 else r[0]

    elif args.command == "float":
        r = gen.random_float(args.min, args.max, count=args.count, decimals=args.decimals)
        result = r if args.count > 1 else r[0]

    elif args.command == "string":
        r = gen.random_string(args.length, charset=args.charset, count=args.count)
        result = r if args.count > 1 else r[0]

    elif args.command == "lorem":
        result = gen.lorem_ipsum(
            paragraphs=args.paragraphs or 1,
            words=args.words,
            sentences=args.sentences,
        )

    elif args.command == "hex":
        results = [
            gen.random_hex(args.bytes_count, separator=args.separator,
                           uppercase=args.uppercase)
            for _ in range(args.count)
        ]
        result = results if args.count > 1 else results[0]

    elif args.command == "choice":
        r = gen.random_choice(args.items, count=args.count, unique=args.unique)
        result = r if args.count > 1 else r[0]

    elif args.command == "shuffle":
        result = gen.shuffle(args.items)

    elif args.command == "mac":
        results = [gen.mac_address(format=args.format) for _ in range(args.count)]
        result = results if args.count > 1 else results[0]

    elif args.command == "color":
        results = [gen.color(format=args.format) for _ in range(args.count)]
        result = results if args.count > 1 else results[0]

    elif args.command == "token":
        results = [
            gen.token(args.bytes, url=args.url)
            for _ in range(args.count)
        ]
        result = results if args.count > 1 else results[0]

    else:
        print(f"Unknown command: {args.command}", file=sys.stderr)
        return 1

    # Output
    if args.output_json:
        if isinstance(result, list):
            print(json.dumps(result, indent=2))
        else:
            print(json.dumps([result], indent=2))
    else:
        if isinstance(result, list):
            for item in result:
                print(item)
        else:
            print(result)

    return 0


def main() -> int:
    """Parse args and run the tool."""
    # Pre-scan for --json so it works both before and after subcommand
    argv = list(sys.argv[1:])
    json_mode = "--json" in argv
    if json_mode:
        argv.remove("--json")
        # Re-insert at the beginning so parent parser sees it
        argv.insert(0, "--json")

    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return run(args)
    except (ValueError, OSError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
