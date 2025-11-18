"""
Simple HTTP Server for Student Attendance Tracker
Serves the student-tracker.html on port 3000
"""
from http.server import HTTPServer, SimpleHTTPRequestHandler
import os

class CORSRequestHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

def run(server_class=HTTPServer, handler_class=CORSRequestHandler, port=3000):
    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    print(f"🚀 Student Attendance Tracker running on http://localhost:{port}/student-tracker.html")
    print(f"📍 Access the tracker at: http://localhost:{port}/student-tracker.html")
    print("Press Ctrl+C to stop the server")
    httpd.serve_forever()

if __name__ == '__main__':
    run()
