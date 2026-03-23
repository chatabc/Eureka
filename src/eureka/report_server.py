from __future__ import annotations

from functools import partial
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


class ReportHandler(SimpleHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802
        if self.path in {'/', ''}:
            self.send_response(HTTPStatus.FOUND)
            self.send_header('Location', '/benchmark_report.html')
            self.end_headers()
            return
        super().do_GET()


def serve_reports(directory: str | Path, host: str = '127.0.0.1', port: int = 8000) -> None:
    report_dir = Path(directory).resolve()
    if not report_dir.exists():
        raise SystemExit(f'Report directory does not exist: {report_dir}')

    handler = partial(ReportHandler, directory=str(report_dir))
    server = ThreadingHTTPServer((host, port), handler)
    print(f'Serving reports from {report_dir}')
    print(f'Open http://{host}:{port}/benchmark_report.html')
    print('Press Ctrl+C to stop the server.')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
