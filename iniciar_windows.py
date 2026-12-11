import hashlib
import subprocess
import sys
from pathlib import Path


def prepare_windows_environment(project):
    requirements = project / 'requirements.txt'
    fingerprint = hashlib.sha256(requirements.read_bytes()).hexdigest()
    environment = project / '.venv'
    python = environment / 'Scripts' / 'python.exe'
    marker = environment / '.requirements-sha256'

    usable = False
    if python.is_file():
        try:
            usable = subprocess.run(
                [python, '-c', 'import sys; sys.exit(sys.prefix == sys.base_prefix or sys.version_info < (3, 9))'],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            ).returncode == 0
        except OSError:
            pass
    if not usable:
        marker.unlink(missing_ok=True)
        print('Preparando el entorno de Python...', flush=True)
        subprocess.run([sys.executable, '-m', 'venv', environment], check=True)

    pip = environment / 'Scripts' / 'pip.exe'
    if pip.is_file() and marker.is_file() and marker.read_bytes().strip() == fingerprint.encode('ascii'):
        return python

    marker.unlink(missing_ok=True)
    print('Instalando o actualizando las dependencias...', flush=True)
    if not pip.is_file():
        subprocess.run([python, '-m', 'ensurepip', '--upgrade', '--default-pip'], check=True)
    subprocess.run([python, '-m', 'pip', 'install', '--disable-pip-version-check', '-r', requirements], cwd=project, check=True)
    if hashlib.sha256(requirements.read_bytes()).hexdigest() != fingerprint:
        raise RuntimeError('requirements.txt cambió durante la instalación. Vuelva a abrir INICIAR.bat.')
    marker.write_text(fingerprint + '\n', encoding='ascii')
    return python


def main():
    import msvcrt

    project = Path(__file__).resolve().parent
    try:
        with (project / '.inicio-windows.lock').open('a+b') as lock:
            lock.seek(0)
            try:
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError as error:
                raise RuntimeError('No se pudo reservar el entorno. Cierre otros iniciadores y vuelva a abrir INICIAR.bat.') from error
            python = prepare_windows_environment(project)
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f'No se pudo preparar la aplicación. {error}', file=sys.stderr)
        return 1

    print('Abra http://127.0.0.1:5050 en el navegador y deje esta ventana abierta.', flush=True)
    return subprocess.run([python, 'app.py'], cwd=project).returncode


if __name__ == '__main__':
    sys.exit(main())
