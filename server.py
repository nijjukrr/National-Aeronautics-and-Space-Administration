import os
import sys
import re
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

PORT = 8000

class RangeHTTPRequestHandler(SimpleHTTPRequestHandler):
    """SimpleHTTPRequestHandler with support for HTTP Range requests (206 Partial Content)."""
    
    def send_head(self):
        if 'Range' not in self.headers:
            return super().send_head()
        
        path = self.translate_path(self.path)
        if os.path.isdir(path):
            return super().send_head()
        
        try:
            f = open(path, 'rb')
        except OSError:
            self.send_error(404, "File not found")
            return None
        
        fs = os.fstat(f.fileno())
        total_length = fs.st_size
        range_header = self.headers['Range']
        match = re.match(r'^bytes=(\d*)-(\d*)$', range_header.strip())
        
        if not match:
            self.send_error(416, "Requested Range Not Satisfiable")
            f.close()
            return None
        
        start_str, end_str = match.groups()
        if start_str and end_str:
            start = int(start_str)
            end = int(end_str)
        elif start_str:
            start = int(start_str)
            end = total_length - 1
        elif end_str:
            end = total_length - 1
            start = max(0, total_length - int(end_str))
        else:
            self.send_error(416, "Requested Range Not Satisfiable")
            f.close()
            return None
            
        if start >= total_length or end >= total_length or start > end:
            self.send_error(416, "Requested Range Not Satisfiable")
            self.send_header("Content-Range", f"bytes */{total_length}")
            self.end_headers()
            f.close()
            return None
            
        content_length = end - start + 1
        self.send_response(206)
        ctype = self.guess_type(path)
        self.send_header("Content-type", ctype)
        self.send_header("Content-Range", f"bytes {start}-{end}/{total_length}")
        self.send_header("Content-Length", str(content_length))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Last-Modified", self.date_time_string(fs.st_mtime))
        self.end_headers()
        
        f.seek(start)
        # Wrap file to only read up to content_length
        return RangeFileWrapper(f, content_length)

class RangeFileWrapper:
    def __init__(self, f, length):
        self.f = f
        self.length = length
        self.bytes_read = 0

    def read(self, size=-1):
        if self.bytes_read >= self.length:
            return b""
        if size < 0:
            to_read = self.length - self.bytes_read
        else:
            to_read = min(size, self.length - self.bytes_read)
        data = self.f.read(to_read)
        self.bytes_read += len(data)
        return data

    def close(self):
        self.f.close()

if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    server = ThreadingHTTPServer(('0.0.0.0', PORT), RangeHTTPRequestHandler)
    print(f"Serving HTTP with Range requests on http://localhost:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
