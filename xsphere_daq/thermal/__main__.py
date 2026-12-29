"""python -m xsphere_daq.thermal COMMAND ...: thermalnet's command line on the cryostat.

    python -m xsphere_daq.thermal steady --sink 130 --hold top=168.3 --hold bottom=167.4 --hold nozzle=169.2
    python -m xsphere_daq.thermal serve --port 8021         # the page beside a running panel, read-only
    python -m xsphere_daq.thermal do geometry | mesh | fit | figures

--help lists the commands; leave out PROJECT, it is the cryostat. serve reads the panel on
http://127.0.0.1:8000 unless told another with --live.
"""
import sys

from thermalnet import cli

from . import PROJECT


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0].startswith("-") or argv[0] == "materials":
        return cli.main(argv or ["--help"])
    if argv[0] == "serve" and "--live" not in argv:
        argv += ["--live", "http://127.0.0.1:8000"]
    return cli.main([argv[0], PROJECT, *argv[1:]])


if __name__ == "__main__":
    sys.exit(main())
