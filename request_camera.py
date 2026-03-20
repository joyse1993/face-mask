#!/usr/bin/env python3
"""Request camera permission on macOS via AVFoundation."""
import subprocess
import sys

script = '''
import AVFoundation
import Foundation

status = AVFoundation.AVCaptureDevice.authorizationStatusForMediaType_(AVFoundation.AVMediaTypeVideo)

if status == 0:  # notDetermined
    print("REQUESTING")
    semaphore = Foundation.NSCondition.alloc().init()
    result = [None]

    def handler(granted):
        result[0] = granted
        semaphore.lock()
        semaphore.signal()
        semaphore.unlock()

    AVFoundation.AVCaptureDevice.requestAccessForMediaType_completionHandler_(
        AVFoundation.AVMediaTypeVideo, handler
    )
    semaphore.lock()
    semaphore.waitUntilDate_(Foundation.NSDate.dateWithTimeIntervalSinceNow_(30))
    semaphore.unlock()

    if result[0]:
        print("GRANTED")
    else:
        print("DENIED")
elif status == 3:  # authorized
    print("ALREADY_GRANTED")
elif status == 2:  # denied
    print("DENIED")
elif status == 1:  # restricted
    print("RESTRICTED")
'''

try:
    import AVFoundation
    exec(script)
except ImportError:
    print("Trying with system Python + pyobjc...")
    result = subprocess.run(
        [sys.executable, "-c", """
import subprocess, sys
try:
    import objc
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyobjc-framework-AVFoundation", "-q"])

import AVFoundation, Foundation
status = AVFoundation.AVCaptureDevice.authorizationStatusForMediaType_(AVFoundation.AVMediaTypeVideo)
print(f"STATUS={status}")
if status == 0:
    import threading
    event = threading.Event()
    granted_result = [False]
    def cb(granted):
        granted_result[0] = granted
        event.set()
    AVFoundation.AVCaptureDevice.requestAccessForMediaType_completionHandler_(
        AVFoundation.AVMediaTypeVideo, cb)
    event.wait(30)
    print("GRANTED" if granted_result[0] else "DENIED")
elif status == 3:
    print("ALREADY_GRANTED")
else:
    print("DENIED_OR_RESTRICTED")
"""],
        capture_output=True, text=True
    )
    print(result.stdout.strip())
    if result.stderr.strip():
        print(result.stderr.strip(), file=sys.stderr)
