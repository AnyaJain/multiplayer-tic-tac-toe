WebSocket error: 
error { target: WebSocket, isTrusted: true, srcElement: WebSocket, currentTarget: WebSocket, eventPhase: 2, bubbles: false, cancelable: false, returnValue: true, defaultPrevented: false, composed: false, … }
​
bubbles: false
​
cancelBubble: false
​
cancelable: false
​
composed: false
​
currentTarget: null
​
defaultPrevented: false
​
eventPhase: 0
​
explicitOriginalTarget: WebSocket { url: "ws://localhost:8000/ws/2025117002", readyState: 3, bufferedAmount: 0, … }
​
isTrusted: true
​
originalTarget: WebSocket { url: "ws://localhost:8000/ws/2025117002", readyState: 3, bufferedAmount: 0, … }
​
returnValue: true
​
srcElement: WebSocket { url: "ws://localhost:8000/ws/2025117002", readyState: 3, bufferedAmount: 0, … }
​
target: WebSocket { url: "ws://localhost:8000/ws/2025117002", readyState: 3, bufferedAmount: 0, … }
​
timeStamp: 74195
​
type: "error"
​
<get isTrusted()>: function isTrusted()
​
<prototype>: EventPrototype { composedPath: composedPath(), stopPropagation: stopPropagation(), stopImmediatePropagation: stopImmediatePropagation(), … }
lobby.js:69:17
    onerror http://localhost:8000/static/lobby.js:69
    (Async: EventHandlerNonNull)
    connectWebSocket http://localhost:8000/static/lobby.js:68
    (Async: setTimeout handler)
    onclose http://localhost:8000/static/lobby.js:77
    (Async: EventHandlerNonNull)
    connectWebSocket http://localhost:8000/static/lobby.js:73
    (Async: setTimeout handler)
    onclose http://localhost:8000/static/lobby.js:77
    (Async: EventHandlerNonNull)
    connectWebSocket http://localhost:8000/static/lobby.js:73
    (Async: setTimeout handler)
    onclose http://localhost:8000/static/lobby.js:77
    (Async: EventHandlerNonNull)
    connectWebSocket http://localhost:8000/static/lobby.js:73
    (Async: setTimeout handler)
    onclose http://localhost:8000/static/lobby.js:77
    (Async: EventHandlerNonNull)
    connectWebSocket http://localhost:8000/static/lobby.js:73
    (Async: setTimeout handler)
    onclose http://localhost:8000/static/lobby.js:77
    (Async: EventHandlerNonNull)
    connectWebSocket http://localhost:8000/static/lobby.js:73
    (Async: setTimeout handler)
    onclose http://localhost:8000/static/lobby.js:77
    (Async: EventHandlerNonNull)
    connectWebSocket http://localhost:8000/static/lobby.js:73
    (Async: setTimeout handler)
    onclose http://localhost:8000/static/lobby.js:77
    (Async: EventHandlerNonNull)
    connectWebSocket http://localhost:8000/static/lobby.js:73
    (Async: setTimeout handler)
    onclose http://localhost:8000/static/lobby.js:77
    (Async: EventHandlerNonNull)
    connectWebSocket http://localhost:8000/static/lobby.js:73
    (Async: setTimeout handler)
    onclose http://localhost:8000/static/lobby.js:77
    (Async: EventHandlerNonNull)
    connectWebSocket http://localhost:8000/static/lobby.js:73
    (Async: setTimeout handler)
    onclose http://localhost:8000/static/lobby.js:77
    (Async: EventHandlerNonNull)
    connectWebSocket http://localhost:8000/static/lobby.js:73
    (Async: setTimeout handler)
    onclose http://localhost:8000/static/lobby.js:77
    (Async: EventHandlerNonNull)
    connectWebSocket http://localhost:8000/static/lobby.js:73
    init http://localhost:8000/static/lobby.js:20
    <anonymous> http://localhost:8000/static/lobby.js:13

@2
============ SCRAPER END =======
root@487a4f896f0d:/app# uvicorn main:app --host 0.0.0.0 --port 8000
AUTH.py has STARTED
Scanning for duplicate UIDs...
No duplicates found. Database is clean.
REALLLLLLLY LENGTHY WAIT COMING
Traceback (most recent call last):
  File "/usr/local/bin/uvicorn", line 8, in <module>
    sys.exit(main())
             ^^^^^^
  File "/usr/local/lib/python3.11/site-packages/click/core.py", line 1485, in __call__
    return self.main(*args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/click/core.py", line 1406, in main
    rv = self.invoke(ctx)
         ^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/click/core.py", line 1269, in invoke
    return ctx.invoke(self.callback, **ctx.params)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/click/core.py", line 824, in invoke
    return callback(*args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/uvicorn/main.py", line 433, in main
    run(
  File "/usr/local/lib/python3.11/site-packages/uvicorn/main.py", line 606, in run
    server.run()
  File "/usr/local/lib/python3.11/site-packages/uvicorn/server.py", line 75, in run
    return asyncio_run(self.serve(sockets=sockets), loop_factory=self.config.get_loop_factory())
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/uvicorn/_compat.py", line 30, in asyncio_run
    return runner.run(main)
           ^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/asyncio/runners.py", line 118, in run
    return self._loop.run_until_complete(task)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "uvloop/loop.pyx", line 1518, in uvloop.loop.Loop.run_until_complete
  File "/usr/local/lib/python3.11/site-packages/uvicorn/server.py", line 79, in serve
    await self._serve(sockets)
  File "/usr/local/lib/python3.11/site-packages/uvicorn/server.py", line 86, in _serve
    config.load()
  File "/usr/local/lib/python3.11/site-packages/uvicorn/config.py", line 441, in load
    self.loaded_app = import_from_string(self.app)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/uvicorn/importer.py", line 19, in import_from_string
    module = importlib.import_module(module_str)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/importlib/__init__.py", line 126, in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<frozen importlib._bootstrap>", line 1204, in _gcd_import
  File "<frozen importlib._bootstrap>", line 1176, in _find_and_load
  File "<frozen importlib._bootstrap>", line 1147, in _find_and_load_unlocked
  File "<frozen importlib._bootstrap>", line 690, in _load_unlocked
  File "<frozen importlib._bootstrap_external>", line 940, in exec_module
  File "<frozen importlib._bootstrap>", line 241, in _call_with_frames_removed
  File "/app/main.py", line 9, in <module>
    from utils.auth import login_with_face, logout, get_uid_from_session
  File "/app/utils/auth.py", line 51, in <module>
    for count, doc in enumerate(images_col.find({}, {"uid": 1, "image_bytes": 1, "_id": 0}), start=1):
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/cursor.py", line 1289, in __next__
    return self.next()
           ^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/cursor.py", line 1265, in next
    if len(self._data) or self._refresh():
                          ^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/cursor.py", line 1213, in _refresh
    self._send_message(q)
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/cursor.py", line 1108, in _send_message
    response = client._run_operation(
               ^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/_csot.py", line 125, in csot_wrapper
    return func(self, *args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/mongo_client.py", line 1938, in _run_operation
    return self._retryable_read(
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/mongo_client.py", line 2048, in _retryable_read
    return self._retry_internal(
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/_csot.py", line 125, in csot_wrapper
    return func(self, *args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/mongo_client.py", line 2014, in _retry_internal
    ).run()
      ^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/mongo_client.py", line 2763, in run
    return self._read() if self._is_read else self._write()
           ^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/mongo_client.py", line 2924, in _read
    return self._func(self._session, self._server, conn, read_pref)  # type: ignore
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/mongo_client.py", line 1929, in _cmd
    return server.run_operation(
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/helpers.py", line 47, in inner
    return func(*args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/server.py", line 208, in run_operation
    reply = conn.receive_message(request_id)
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/pool.py", line 454, in receive_message
    self._raise_connection_failure(error)
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/pool.py", line 451, in receive_message
    return receive_message(self, request_id, self.max_message_size)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/network_layer.py", line 759, in receive_message
    length, _, response_to, op_code = _UNPACK_HEADER(receive_data(conn, 16, deadline))
                                                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/network_layer.py", line 361, in receive_data
    raise _OperationCancelled("operation cancelled") from None
pymongo.errors._OperationCancelled: operation cancelled
root@487a4f896f0d:/app# uvicorn main:app --host 0.0.0.0 --port 8000
AUTH.py has STARTED
Scanning for duplicate UIDs...
No duplicates found. Database is clean.
REALLLLLLLY LENGTHY WAIT COMING
Traceback (most recent call last):
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/pool.py", line 451, in receive_message
    return receive_message(self, request_id, self.max_message_size)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/network_layer.py", line 759, in receive_message
    length, _, response_to, op_code = _UNPACK_HEADER(receive_data(conn, 16, deadline))
                                                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/network_layer.py", line 379, in receive_data
    raise OSError("connection closed")
OSError: connection closed

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "/usr/local/bin/uvicorn", line 8, in <module>
    sys.exit(main())
             ^^^^^^
  File "/usr/local/lib/python3.11/site-packages/click/core.py", line 1485, in __call__
    return self.main(*args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/click/core.py", line 1406, in main
    rv = self.invoke(ctx)
         ^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/click/core.py", line 1269, in invoke
    return ctx.invoke(self.callback, **ctx.params)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/click/core.py", line 824, in invoke
    return callback(*args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/uvicorn/main.py", line 433, in main
    run(
  File "/usr/local/lib/python3.11/site-packages/uvicorn/main.py", line 606, in run
    server.run()
  File "/usr/local/lib/python3.11/site-packages/uvicorn/server.py", line 75, in run
    return asyncio_run(self.serve(sockets=sockets), loop_factory=self.config.get_loop_factory())
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/uvicorn/_compat.py", line 30, in asyncio_run
    return runner.run(main)
           ^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/asyncio/runners.py", line 118, in run
    return self._loop.run_until_complete(task)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "uvloop/loop.pyx", line 1518, in uvloop.loop.Loop.run_until_complete
  File "/usr/local/lib/python3.11/site-packages/uvicorn/server.py", line 79, in serve
    await self._serve(sockets)
  File "/usr/local/lib/python3.11/site-packages/uvicorn/server.py", line 86, in _serve
    config.load()
  File "/usr/local/lib/python3.11/site-packages/uvicorn/config.py", line 441, in load
    self.loaded_app = import_from_string(self.app)
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/uvicorn/importer.py", line 19, in import_from_string
    module = importlib.import_module(module_str)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/importlib/__init__.py", line 126, in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<frozen importlib._bootstrap>", line 1204, in _gcd_import
  File "<frozen importlib._bootstrap>", line 1176, in _find_and_load
  File "<frozen importlib._bootstrap>", line 1147, in _find_and_load_unlocked
  File "<frozen importlib._bootstrap>", line 690, in _load_unlocked
  File "<frozen importlib._bootstrap_external>", line 940, in exec_module
  File "<frozen importlib._bootstrap>", line 241, in _call_with_frames_removed
  File "/app/main.py", line 9, in <module>
    from utils.auth import login_with_face, logout, get_uid_from_session
  File "/app/utils/auth.py", line 51, in <module>
    for count, doc in enumerate(images_col.find({}, {"uid": 1, "image_bytes": 1, "_id": 0}), start=1):
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/cursor.py", line 1289, in __next__
    return self.next()
           ^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/cursor.py", line 1265, in next
    if len(self._data) or self._refresh():
                          ^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/cursor.py", line 1213, in _refresh
    self._send_message(q)
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/cursor.py", line 1108, in _send_message
    response = client._run_operation(
               ^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/_csot.py", line 125, in csot_wrapper
    return func(self, *args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/mongo_client.py", line 1938, in _run_operation
    return self._retryable_read(
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/mongo_client.py", line 2048, in _retryable_read
    return self._retry_internal(
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/_csot.py", line 125, in csot_wrapper
    return func(self, *args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/mongo_client.py", line 2014, in _retry_internal
    ).run()
      ^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/mongo_client.py", line 2763, in run
    return self._read() if self._is_read else self._write()
           ^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/mongo_client.py", line 2924, in _read
    return self._func(self._session, self._server, conn, read_pref)  # type: ignore
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/mongo_client.py", line 1929, in _cmd
    return server.run_operation(
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/helpers.py", line 47, in inner
    return func(*args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/server.py", line 208, in run_operation
    reply = conn.receive_message(request_id)
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/pool.py", line 454, in receive_message
    self._raise_connection_failure(error)
  File "/usr/local/lib/python3.11/site-packages/pymongo/synchronous/pool.py", line 628, in _raise_connection_failure
    _raise_connection_failure(self.address, error, timeout_details=details)
  File "/usr/local/lib/python3.11/site-packages/pymongo/pool_shared.py", line 148, in _raise_connection_failure
    raise AutoReconnect(msg) from error
pymongo.errors.AutoReconnect: ac-egqpe8u-shard-00-01.zt0pefj.mongodb.net:27017: connection closed (configured timeouts: connectTimeoutMS: 20000.0ms)
root@487a4f896f0d:/app# 

!!!happened because internet crash