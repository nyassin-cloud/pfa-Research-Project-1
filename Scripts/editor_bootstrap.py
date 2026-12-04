"""Project-local Unreal editor jobs. No sockets, external commands, or downloads."""
import json
import pathlib
import runpy
import time
import traceback
import unreal

ROOT = pathlib.Path(unreal.Paths.project_dir()).resolve()
SCRIPTS = ROOT / 'Scripts'
QUEUE = ROOT / 'Saved' / 'EditorJobs'
QUEUE.mkdir(parents=True, exist_ok=True)
OPERATIONS = {'audit': 'audit_assets.py', 'inventory': 'inventory_content.py',
              'create_character': 'create_character.py'}
last_poll = 0.0
busy = False

def tick(_delta):
    global last_poll, busy
    if busy:
        return
    if time.monotonic() - last_poll < .5:
        return
    last_poll = time.monotonic()
    for request_file in sorted(QUEUE.glob('*.request.json')):
        result_file = request_file.with_name(request_file.name.replace('.request.json', '.result.json'))
        if result_file.exists():
            continue
        busy = True
        result = {'request': request_file.name, 'ok': False}
        try:
            request = json.loads(request_file.read_text(encoding='utf-8-sig'))
            operation = request['operation']
            if operation not in OPERATIONS:
                raise ValueError('Unsupported project operation: ' + operation)
            result['operation'] = operation
            namespace = runpy.run_path(str(SCRIPTS / OPERATIONS[operation]),
                                      init_globals={'AR_REQUEST': request})
            result['data'] = namespace.get('AR_RESULT', {'completed': True})
            result['ok'] = True
        except Exception:
            result['error'] = traceback.format_exc()
            unreal.log_error(result['error'])
        result_file.write_text(json.dumps(result, indent=2), encoding='utf-8')
        busy = False
        break

# Re-running the startup script replaces its own callback, not other editor jobs.
if hasattr(unreal, '_arabian_runner_job_callback'):
    unreal.unregister_slate_post_tick_callback(unreal._arabian_runner_job_callback)
unreal._arabian_runner_job_callback = unreal.register_slate_post_tick_callback(tick)
(QUEUE / 'editor-ready.json').write_text(json.dumps({
    'project': str(ROOT), 'engine': unreal.SystemLibrary.get_engine_version(),
    'connection': 'local project job files only',
}), encoding='utf-8')
unreal.log('Arabian Runner project editor jobs ready.')

runpy.run_path(str(SCRIPTS / "watch_scene_view.py"))
