---
title: Python으로 만드는 Windows 11 전역 프랑스어 악상 입력기
created: 2026-08-15
updated: 2026-08-15
type: guide
tags: [python, project, github]
sources:
  - https://french.typeit.org/
  - https://learn.microsoft.com/en-us/windows/win32/winmsg/lowlevelkeyboardproc
  - https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-setwindowshookexw
  - https://learn.microsoft.com/en-us/windows/win32/api/winuser/ns-winuser-kbdllhookstruct
  - https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-sendinput
  - https://learn.microsoft.com/en-us/windows/win32/api/winuser/ns-winuser-keybdinput
  - https://docs.python.org/3/using/windows.html
  - https://pyinstaller.org/en/stable/
  - https://jrsoftware.org/isinfo.php
  - https://jrsoftware.org/ishelp/topic_setup_appid.htm
  - https://jrsoftware.org/ishelp/topic_setup_appmutex.htm
  - https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/smartscreen-reputation
  - https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases
  - https://www.afnor.org/actualites/clavier-francais-norme-volontaire-ecriture-francais/
  - https://www.academie-francaise.fr/questions-de-langue
  - https://raw.githubusercontent.com/unicode-org/cldr/main/common/main/fr.xml
status: growing
confidence: medium
---

# Python으로 만드는 Windows 11 전역 프랑스어 악상 입력기

이 문서는 빈 폴더에서 시작해 Python으로 Windows 11 전역 입력기를 만들고, 테스트하고, installer로 포장해 GitHub Releases에 공개하는 한 파일 완결 가이드다. 실제 프로그램을 대신 구현한 결과 보고서가 아니라, 직접 구현하며 Python·Windows API·테스트·배포를 학습하기 위한 제작 명세다.

> **근거 수준**
>
> - **현재 실행 검증**: 2026-08-15에 이 가이드에서 22개 파일을 추출해 Windows 11·Python 3.12.13에서 AST 16개, import, pytest 22개, PyInstaller 6.21.0 onedir build와 빌드 EXE 3초 기동을 확인한 결과. 목표인 Python 3.14.6 실행 증거는 아니다.
> - **정적 검증**: Python 문법, import 관계, Inno Setup script, 파일 트리와 명령의 일치 여부를 검사한 결과
> - **공식 문서 확인**: Microsoft, Python, PyInstaller, Inno Setup, GitHub, AFNOR, Académie française, Unicode CLDR 문서로 확인한 내용
> - **사용자 확인 필요**: 실제 Windows 전역 hook 입력, 여러 앱의 입력창, IME 조합 중 입력, Python 3.14.6 재검증, Inno Setup compile과 설치·업그레이드·제거, SmartScreen, GitHub Release
> - **예상 결과**: 사용자가 실행할 때 보여야 하는 예시이며 현재 성공 증거가 아님

## 1. 왜 이 프로젝트를 만드는가

프랑스어 AZERTY 배열은 물리적인 영문 QWERTY 키보드와 다르다. 불어불문학 전공 당시에는 자판을 전환하고 배열을 다시 익히는 비용이 컸지만, TypeIt의 “Alt를 누른 채 같은 알파벳을 반복해 악상 문자를 고르는 방식”은 기억하기 쉬웠다. 이제 Python을 배운 개발자 전환 학습자로서 이 불편을 Windows 전역 도구로 해결한다.

포트폴리오에서는 “프랑스어를 안다”가 아니라 다음 문제 해결 흐름을 보여준다.

1. 전공 경험에서 반복되는 입력 불편을 발견했다.
2. 참고 서비스의 사용자 경험을 직접 관찰했다.
3. Windows 입력 API를 Python `ctypes`로 연결했다.
4. 상태 전이를 OS 코드와 분리해 자동 테스트했다.
5. Python이 없는 사용자도 설치할 수 있게 exe와 installer 배포 흐름을 설계했다.

## 2. 완성 동작과 MVP 경계

### 2.1 완성 동작

- Windows 11의 한국어·영어 QWERTY 배열은 그대로 둔다.
- 왼쪽 Alt를 누른 채 지원 알파벳을 누르면 현재 포커스가 있는 앱에 악상 문자가 즉시 들어간다.
- 같은 다중 문자 키를 다시 누르면 직전 한 글자를 지우고 다음 문자로 교체한다.
- 왼쪽 Alt를 놓으면 현재 문자가 확정되고 상태가 초기화된다.
- system tray의 `종료` 메뉴로 안전하게 hook을 해제한다.
- 동일한 사용자 세션에서 두 번 실행되지 않는다.

```python
ACCENT_SEQUENCES = {
    "e": ["é", "è", "ê", "ë"],
    "u": ["ù", "û", "ü"],
    "y": ["ÿ"],
    "a": ["à", "â", "æ"],
    "c": ["ç"],
    "i": ["ï", "î"],
    "o": ["ô", "œ"],
}
```

이 순서는 고정 요구사항이다. `y`, `c`는 대체할 다음 문자가 없으므로 반복할 때마다 `ÿ`, `ç`를 새로 추가한다.

### 2.2 하지 않을 일

- Windows 자판 배열 변경
- 대문자 악상, Shift/Caps Lock 입력
- 설정 화면, 계정, 서버, 데이터베이스, 사용 분석
- 키 입력 내용 기록
- 모든 게임, 보안 입력창, 원격 세션, 관리자 권한 앱 호환 보장
- 자동 업데이트 서버와 유료 코드 서명

## 3. TypeIt에서 직접 관찰한 사용자 경험

2026-08-15에 `https://french.typeit.org/`의 편집 영역을 직접 조작했다.

| 입력 | 관찰 결과 | 해석 |
|---|---|---|
| Alt를 유지하며 `E` 1~5회 | `é`, `è`, `ê`, `ë`, 다시 `é` | 같은 자리에 즉시 입력되고 다음 입력에서 교체·순환 |
| Alt를 유지하며 `Y` 3회 | `ÿÿÿ` | 단일 문자 키는 추가 |
| Alt를 유지하며 `C` 3회 | `ççç` | 단일 문자 키는 추가 |
| Alt를 유지하며 `E`, `A` | `éà` | 다른 지원 키로 바꾸면 앞 문자는 확정 |

사이트 도움말은 Alt와 해당 문자를 사용한다고 설명하고, 버튼은 `à â æ ç é è ê ë ï î ô œ ù û ü ÿ`를 표시한다. Shift+버튼은 대문자를 넣는다. 사이트에는 `€`, 따옴표, guillemet, dash도 있지만 이 프로젝트의 문자 MVP에는 포함하지 않는다. 사이트 소스 코드는 사용하지 않고 관찰된 상호작용만 독자적으로 재현한다.

## 4. 프랑스어 문자 범위 판단

Unicode CLDR의 현대 프랑스어 main exemplar는 기본 알파벳 외에 `à â æ ç é è ê ë î ï ô œ ù û ü ÿ`를 포함한다. 고정 MVP 목록은 이 소문자 집합을 빠짐없이 담는다.

| 범위 | 문자 | 이번 버전 |
|---|---|---|
| 고정 MVP | `à â æ ç é è ê ë î ï ô œ ù û ü ÿ` | 구현 |
| 대문자 대응 | `À Â Æ Ç É È Ê Ë Î Ï Ô Œ Ù Û Ü Ÿ` | 후속 선택 기능 |
| 외래어·인명·옛 표기 보조 | CLDR auxiliary의 `á å ä ã ā ć ē í ì ī ĳ ñ ó ò ö õ ø ř š ſ ß ú ǔ` 등 | 후속 검토 |
| 문자 아닌 프랑스어 문장부호 | `’ « » – —`와 좁은 줄바꿈 방지 공백 등 | 별도 기능 후보 |
| 표준 프랑스어 입력 범위 밖 | 다른 언어의 일반 확장 라틴·IPA 전체 | 제외 |

Académie française는 대문자에서도 accent, tréma, cédille를 생략하지 않는 것이 올바른 표기라고 설명한다. AFNOR도 프랑스어의 두 ligature `æ`, `œ`와 대문자 `Æ`, `Œ` 입력 필요성을 명시한다. 따라서 대문자 지원은 필요하지만 Shift/Caps Lock 상태 설계가 추가되므로 MVP에 몰래 섞지 않는다.

## 5. 기술 접근 비교와 선택

| 접근 | 전역 감지·선택 억제 | Unicode 전송 | 유지보수·패키징 | 판단 |
|---|---|---|---|---|
| `ctypes` + Win32 hook/`SendInput` | `WH_KEYBOARD_LL` callback이 처리 이벤트에 nonzero를 반환해 직접 억제 | `KEYEVENTF_UNICODE`와 `VK_PACKET`을 직접 사용 | Python 표준 라이브러리이며 구조 선언 책임은 프로젝트에 있음 | **선택** |
| `pywin32` | Win32 API 접근 가능하지만 low-level hook과 구조를 여전히 이해해야 함 | API wrapper 또는 구조 선언 필요 | 2026-06 build 312, Python 3.14 wheel 제공; 프로젝트에는 기능이 과함 | 보류 |
| `pynput` | Windows filter에서 `suppress_event()`로 선택 억제 가능 | controller 추상화 사용 | 2026-05 1.8.2; 편하지만 injected/Alt 처리 세부가 library 내부에 숨음 | 대안 |
| `keyboard` | Windows에서 suppression 지원 | 자체 `write` 경로 | PyPI 최신 릴리스가 2020년이며 modifier 정규화가 좌우 구분 요구와 충돌하기 쉬움 | 제외 |

선택 이유는 다음과 같다.

- Windows 11 전용 포트폴리오에서 Python이 Win32 구조와 callback을 어떻게 연결하는지 드러난다.
- 지원 문자만 억제하고 `Alt+Tab`, `Alt+F4`, Ctrl 단축키는 통과시킬 수 있다.
- `SendInput` 한 번에 Alt 임시 해제, Backspace, Unicode, Alt 복원을 직렬 전송할 수 있다.
- `KBDLLHOOKSTRUCT.flags`와 `dwExtraInfo`로 주입 이벤트 재귀를 차단한다.
- 관리자 권한이 기본 요구사항은 아니지만 UIPI 때문에 더 높은 integrity level 앱에는 전송할 수 없다.
- PyInstaller가 표준 `ctypes`와 Windows용 tray 의존성을 묶을 수 있다.
- 상태 머신과 event router를 순수 Python으로 분리해 초보자도 단위 테스트할 수 있다.

## 6. 설계와 상태 전이

### 6.1 구성 요소

| 구성 요소 | 책임 |
|---|---|
| `AccentStateMachine` | 문자 순환·추가·확정 결정 |
| `KeyEventRouter` | 왼쪽 Alt, 보조키, 자동 반복, injected 이벤트를 순수 로직으로 판정 |
| `UnicodeInputSender` | Alt 임시 해제 → 선택적 Backspace → Unicode → Alt 복원 |
| `KeyboardHook` | `WH_KEYBOARD_LL` 설치, Windows event를 router에 전달 |
| `SingleInstance` | named mutex로 중복 실행 방지 |
| `TrayApplication` | 상태 아이콘과 종료 메뉴 |

### 6.2 한 번의 입력 흐름

1. hook이 물리 key event를 받는다.
2. injected event면 즉시 다음 hook으로 넘긴다.
3. modifier 상태를 갱신한다.
4. “왼쪽 Alt만 + 지원 문자 keydown”이면 원래 문자 event를 억제한다.
5. 상태 머신이 `추가` 또는 `직전 문자 교체`를 반환한다.
6. sender는 왼쪽 Alt를 논리적으로 잠깐 놓는다. 이 단계가 없으면 Backspace가 일부 앱에서 `Alt+Backspace`로 해석될 수 있다.
7. 교체면 Backspace를 보내고, UTF-16 code unit으로 악상 문자를 보낸 뒤 Alt를 다시 누른 상태로 복원한다.
8. sender가 만든 event는 marker와 injected flag 때문에 이 프로그램에서 다시 처리하지 않는다.

### 6.3 상태 규칙

- `Alt+e`: `é` 추가, 활성 키 `e`, index `0`
- Alt를 유지하고 `e`를 놓았다 다시 누름: Backspace 후 `è`, index `1`
- `Alt+e` 뒤 `a`: `é` 확정, `à` 추가, 활성 키 `a`
- `Alt+y` 반복: 항상 `ÿ` 추가, 활성 순환 상태 없음
- unsupported key 또는 다른 modifier가 개입: 현재 문자를 확정하고 순환 상태만 초기화
- 왼쪽 Alt keyup: 상태 초기화
- keydown 자동 반복: 최초 1회만 처리하고 keyup 전 repeat event는 억제
- 지원 문자 keydown을 소비했다면 Alt가 먼저 올라와도 대응 keyup까지 억제해 orphan keyup을 만들지 않음

## 7. 완성 프로젝트 트리

프로젝트 루트는 `D:\Projects\french-accent-input`으로 고정한다.

```text
D:\Projects\french-accent-input\
├── .gitignore
├── LICENSE
├── README.md
├── pyproject.toml
├── launcher.py
├── FrenchAccentInput.spec
├── assets\
│   └── app.ico
├── installer\
│   └── FrenchAccentInput.iss
├── src\
│   └── french_accent_input\
│       ├── __init__.py
│       ├── __main__.py
│       ├── app.py
│       ├── config.py
│       ├── resources.py
│       ├── routing.py
│       ├── single_instance.py
│       ├── state_machine.py
│       ├── tray.py
│       ├── windows_hook.py
│       └── windows_input.py
├── tests\
│   ├── test_routing.py
│   ├── test_state_machine.py
│   └── test_windows_input.py
└── tools\
    └── create_icon.py
```

`build\`, `dist\`, `installer-dist\`, `.venv\`는 명령 실행 시 생기는 산출물이므로 Git에 올리지 않는다.

## 8. 개발 환경 준비

### 8.1 지원 버전

2026-08-15 기준 Python 최신 안정 계열은 3.14이며 공식 Windows 문서는 3.14가 Windows 10 이상을 지원한다고 설명한다. 이 가이드는 **64-bit Python 3.14.6, Windows 11**을 기준으로 고정한다. PyInstaller 6.21.0은 Python 3.14 지원을 포함한다.

PowerShell에서 확인한다.

```powershell
py install 3.14
py -3.14 --version
py -3.14 -c "import struct; print(struct.calcsize('P') * 8)"
```

예상 결과는 `Python 3.14.6`, `64`다. `py`가 없으면 Python 공식 Windows Install Manager를 설치한 뒤 다시 실행한다.

### 8.2 빈 폴더와 가상환경

```powershell
New-Item -ItemType Directory -Path 'D:\Projects\french-accent-input' -Force
Set-Location 'D:\Projects\french-accent-input'
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

PowerShell 실행 정책 때문에 activation이 막히면 현재 창에서만 다음을 실행한 뒤 다시 활성화한다.

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 8.3 폴더 생성

```powershell
New-Item -ItemType Directory -Force -Path assets, installer, tests, tools
New-Item -ItemType Directory -Force -Path src\french_accent_input
```

## 9. 프로젝트 파일 작성

### 9.1 `pyproject.toml`

```toml
[build-system]
requires = ["setuptools>=80.9,<81"]
build-backend = "setuptools.build_meta"

[project]
name = "french-accent-input"
version = "1.0.0"
description = "Windows 11 global French accent input helper"
readme = "README.md"
requires-python = ">=3.14,<3.15"
license = "MIT"
dependencies = [
    "Pillow==12.3.0",
    "pystray==0.19.5",
]

[project.optional-dependencies]
dev = [
    "pytest==9.1.1",
    "pyinstaller==6.21.0",
    "pyinstaller-hooks-contrib==2026.6",
]

[tool.setuptools]
package-dir = {"" = "src"}

[tool.setuptools.packages.find]
where = ["src"]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
addopts = "-ra"
```

이 파일은 Python 버전, runtime dependency, 개발·테스트 dependency를 한곳에 고정한다. `pystray`는 tray만, Pillow는 아이콘 로드·생성에만 사용한다. 입력 핵심은 표준 라이브러리 `ctypes`다.

설치한다.

```powershell
python -m pip install -e '.[dev]'
python -m pip check
```

### 9.2 `.gitignore`

```gitignore
.venv/
__pycache__/
*.py[cod]
.pytest_cache/
*.egg-info/
build/
dist/
installer-dist/
*.log
```

가상환경, cache, build·installer 산출물과 log가 저장소에 섞이지 않게 한다.

### 9.3 `src/french_accent_input/__init__.py`

```python
"""Windows global French accent input helper."""

__version__ = "1.0.0"
```

package 표식과 앱 버전을 제공한다.

### 9.4 `src/french_accent_input/config.py`

```python
ACCENT_SEQUENCES = {
    "e": ["é", "è", "ê", "ë"],
    "u": ["ù", "û", "ü"],
    "y": ["ÿ"],
    "a": ["à", "â", "æ"],
    "c": ["ç"],
    "i": ["ï", "î"],
    "o": ["ô", "œ"],
}

APP_NAME = "French Accent Input"
MUTEX_NAME = r"Local\FrenchAccentInput-7E26B9E1-1AE4-4B19-AB88-6DF8CC1B8A6A"
INJECTION_MARKER = 0x46524143
```

고정 문자 순서, 사용자에게 보이는 이름, 중복 실행 mutex, injected event marker를 모은다. `INJECTION_MARKER`는 32-bit 범위에도 들어가지만 이 가이드는 64-bit 빌드를 사용한다.

### 9.5 `src/french_accent_input/state_machine.py`

```python
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence


@dataclass(frozen=True)
class Edit:
    text: str
    replace_previous: bool


class AccentStateMachine:
    def __init__(self, sequences: Mapping[str, Sequence[str]]) -> None:
        self._sequences = {
            key.lower(): tuple(values) for key, values in sequences.items()
        }
        if not self._sequences or any(not values for values in self._sequences.values()):
            raise ValueError("Every accent key needs at least one output character.")
        self._active_key: str | None = None
        self._index = 0

    def press(self, key: str) -> Edit:
        normalized = key.lower()
        if normalized not in self._sequences:
            raise KeyError(normalized)

        sequence = self._sequences[normalized]
        if len(sequence) == 1:
            self.reset()
            return Edit(text=sequence[0], replace_previous=False)

        if normalized == self._active_key:
            self._index = (self._index + 1) % len(sequence)
            return Edit(text=sequence[self._index], replace_previous=True)

        self._active_key = normalized
        self._index = 0
        return Edit(text=sequence[0], replace_previous=False)

    def reset(self) -> None:
        self._active_key = None
        self._index = 0
```

이 순수 Python 클래스는 Windows API를 모른다. 입력 키를 받아 “추가할 문자”와 “직전 문자를 교체할지”만 반환하므로 가장 중요한 순환 규칙을 빠르게 테스트할 수 있다.

### 9.6 `src/french_accent_input/routing.py`

```python
from __future__ import annotations

from dataclasses import dataclass

from .config import ACCENT_SEQUENCES
from .state_machine import AccentStateMachine, Edit

VK_TAB = 0x09
VK_F4 = 0x73
VK_LSHIFT = 0xA0
VK_RSHIFT = 0xA1
VK_LCONTROL = 0xA2
VK_RCONTROL = 0xA3
VK_LMENU = 0xA4
VK_RMENU = 0xA5
VK_LWIN = 0x5B
VK_RWIN = 0x5C

MODIFIER_KEYS = {
    VK_LSHIFT,
    VK_RSHIFT,
    VK_LCONTROL,
    VK_RCONTROL,
    VK_LMENU,
    VK_RMENU,
    VK_LWIN,
    VK_RWIN,
}

LETTER_BY_VK = {ord(letter.upper()): letter for letter in ACCENT_SEQUENCES}


@dataclass(frozen=True)
class KeyEvent:
    vk_code: int
    is_key_down: bool
    injected: bool = False


@dataclass(frozen=True)
class RouteResult:
    suppress: bool
    edit: Edit | None = None


class KeyEventRouter:
    def __init__(self) -> None:
        self._machine = AccentStateMachine(ACCENT_SEQUENCES)
        self._modifiers_down: set[int] = set()
        self._consumed_keys: set[int] = set()

    def handle(self, event: KeyEvent) -> RouteResult:
        if event.injected:
            return RouteResult(suppress=False)

        if event.vk_code in MODIFIER_KEYS:
            return self._handle_modifier(event)

        if not event.is_key_down:
            if event.vk_code in self._consumed_keys:
                self._consumed_keys.remove(event.vk_code)
                return RouteResult(suppress=True)
            return RouteResult(suppress=False)

        letter = LETTER_BY_VK.get(event.vk_code)
        if self._is_accent_combo(letter):
            if event.vk_code in self._consumed_keys:
                return RouteResult(suppress=True)
            self._consumed_keys.add(event.vk_code)
            return RouteResult(suppress=True, edit=self._machine.press(letter))

        self._machine.reset()
        return RouteResult(suppress=False)

    def reset_sequence(self) -> None:
        self._machine.reset()

    def _handle_modifier(self, event: KeyEvent) -> RouteResult:
        if event.is_key_down:
            self._modifiers_down.add(event.vk_code)
            if event.vk_code != VK_LMENU:
                self._machine.reset()
        else:
            self._modifiers_down.discard(event.vk_code)
            if event.vk_code == VK_LMENU:
                self._machine.reset()
        return RouteResult(suppress=False)

    def _is_accent_combo(self, letter: str | None) -> bool:
        if letter is None or VK_LMENU not in self._modifiers_down:
            return False
        disallowed = {
            VK_LSHIFT,
            VK_RSHIFT,
            VK_LCONTROL,
            VK_RCONTROL,
            VK_RMENU,
            VK_LWIN,
            VK_RWIN,
        }
        return not bool(self._modifiers_down & disallowed)
```

router는 좌우 modifier를 virtual-key code로 구분한다. 왼쪽 Alt event 자체는 통과시키고 지원 문자만 소비하므로 `Alt+Tab`, `Alt+F4` 같은 기존 동작을 유지한다. 오른쪽 Alt/AltGr, Ctrl, Shift, Windows key가 함께 눌리면 입력기를 작동시키지 않는다.

### 9.7 `src/french_accent_input/windows_input.py`

```python
from __future__ import annotations

import ctypes
from ctypes import wintypes

from .config import INJECTION_MARKER

INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004
VK_BACK = 0x08
VK_LMENU = 0xA4

ULONG_PTR = wintypes.WPARAM


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD),
    ]


class INPUT_UNION(ctypes.Union):
    _fields_ = [
        ("ki", KEYBDINPUT),
        ("mi", MOUSEINPUT),
        ("hi", HARDWAREINPUT),
    ]


class INPUT(ctypes.Structure):
    _anonymous_ = ("payload",)
    _fields_ = [("type", wintypes.DWORD), ("payload", INPUT_UNION)]


user32 = ctypes.WinDLL("user32", use_last_error=True)
user32.SendInput.argtypes = (wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int)
user32.SendInput.restype = wintypes.UINT


def utf16_code_units(text: str) -> list[int]:
    encoded = text.encode("utf-16-le")
    return [
        int.from_bytes(encoded[index : index + 2], "little")
        for index in range(0, len(encoded), 2)
    ]


def _keyboard_input(vk_code: int = 0, scan_code: int = 0, flags: int = 0) -> INPUT:
    return INPUT(
        type=INPUT_KEYBOARD,
        ki=KEYBDINPUT(
            wVk=vk_code,
            wScan=scan_code,
            dwFlags=flags,
            time=0,
            dwExtraInfo=INJECTION_MARKER,
        ),
    )


class UnicodeInputSender:
    def send(self, text: str, replace_previous: bool) -> None:
        events = [_keyboard_input(VK_LMENU, flags=KEYEVENTF_KEYUP)]

        if replace_previous:
            events.extend(
                [
                    _keyboard_input(VK_BACK),
                    _keyboard_input(VK_BACK, flags=KEYEVENTF_KEYUP),
                ]
            )

        for unit in utf16_code_units(text):
            events.extend(
                [
                    _keyboard_input(scan_code=unit, flags=KEYEVENTF_UNICODE),
                    _keyboard_input(
                        scan_code=unit,
                        flags=KEYEVENTF_UNICODE | KEYEVENTF_KEYUP,
                    ),
                ]
            )

        events.append(_keyboard_input(VK_LMENU))
        event_array = (INPUT * len(events))(*events)
        sent = user32.SendInput(len(events), event_array, ctypes.sizeof(INPUT))
        if sent != len(events):
            error_code = ctypes.get_last_error()
            raise OSError(error_code, f"SendInput sent {sent} of {len(events)} events")
```

Microsoft 문서에 따르면 `KEYEVENTF_UNICODE`는 `wVk=0`, `wScan=Unicode code unit`으로 `VK_PACKET` 입력을 만든다. 이 코드는 surrogate pair도 처리하도록 UTF-16LE code unit으로 분해한다. 모든 event를 한 번의 `SendInput` 호출에 넣어 다른 입력이 중간에 끼지 않게 한다.

물리 Alt가 눌린 채 Backspace를 보내면 앱에 따라 Undo 단축키가 될 수 있으므로, 논리 Alt keyup과 keydown을 앞뒤에 넣는다. 이 synthetic event도 marker를 가지며 hook에서는 처리하지 않는다.

### 9.8 `src/french_accent_input/windows_hook.py`

```python
from __future__ import annotations

import ctypes
import threading
from ctypes import wintypes

from .config import INJECTION_MARKER
from .routing import KeyEvent, KeyEventRouter
from .windows_input import UnicodeInputSender

WH_KEYBOARD_LL = 13
HC_ACTION = 0
LLKHF_INJECTED = 0x10
LLKHF_UP = 0x80
WM_QUIT = 0x0012
PM_NOREMOVE = 0x0000

LRESULT = ctypes.c_ssize_t
HHOOK = wintypes.HANDLE
HOOKPROC = ctypes.WINFUNCTYPE(LRESULT, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM)


class KBDLLHOOKSTRUCT(ctypes.Structure):
    _fields_ = [
        ("vkCode", wintypes.DWORD),
        ("scanCode", wintypes.DWORD),
        ("flags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", wintypes.WPARAM),
    ]


user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

user32.SetWindowsHookExW.argtypes = (ctypes.c_int, HOOKPROC, wintypes.HINSTANCE, wintypes.DWORD)
user32.SetWindowsHookExW.restype = HHOOK
user32.CallNextHookEx.argtypes = (HHOOK, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM)
user32.CallNextHookEx.restype = LRESULT
user32.UnhookWindowsHookEx.argtypes = (HHOOK,)
user32.UnhookWindowsHookEx.restype = wintypes.BOOL
user32.GetMessageW.argtypes = (ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT)
user32.GetMessageW.restype = ctypes.c_int
user32.PeekMessageW.argtypes = (
    ctypes.POINTER(wintypes.MSG),
    wintypes.HWND,
    wintypes.UINT,
    wintypes.UINT,
    wintypes.UINT,
)
user32.PeekMessageW.restype = wintypes.BOOL
user32.PostThreadMessageW.argtypes = (wintypes.DWORD, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
user32.PostThreadMessageW.restype = wintypes.BOOL
kernel32.GetModuleHandleW.argtypes = (wintypes.LPCWSTR,)
kernel32.GetModuleHandleW.restype = wintypes.HMODULE
kernel32.GetCurrentThreadId.restype = wintypes.DWORD


class KeyboardHook:
    def __init__(self) -> None:
        self._router = KeyEventRouter()
        self._sender = UnicodeInputSender()
        self._thread: threading.Thread | None = None
        self._thread_id: int | None = None
        self._hook: HHOOK | None = None
        self._ready = threading.Event()
        self._startup_error: BaseException | None = None
        self._callback_error: BaseException | None = None
        self._callback = HOOKPROC(self._hook_callback)

    def start(self) -> None:
        if self._thread is not None:
            return
        self._thread = threading.Thread(target=self._message_loop, name="keyboard-hook")
        self._thread.start()
        if not self._ready.wait(timeout=5):
            raise TimeoutError("Keyboard hook did not start within five seconds.")
        if self._startup_error is not None:
            raise RuntimeError("Keyboard hook startup failed.") from self._startup_error

    def stop(self) -> None:
        if self._thread is None:
            return
        if self._thread_id is not None:
            user32.PostThreadMessageW(self._thread_id, WM_QUIT, 0, 0)
        self._thread.join(timeout=5)
        self._thread = None

    def _message_loop(self) -> None:
        try:
            self._thread_id = kernel32.GetCurrentThreadId()
            module = kernel32.GetModuleHandleW(None)
            self._hook = user32.SetWindowsHookExW(WH_KEYBOARD_LL, self._callback, module, 0)
            if not self._hook:
                raise ctypes.WinError(ctypes.get_last_error())

            message = wintypes.MSG()
            user32.PeekMessageW(ctypes.byref(message), None, 0, 0, PM_NOREMOVE)
            self._ready.set()

            while True:
                result = user32.GetMessageW(ctypes.byref(message), None, 0, 0)
                if result == 0:
                    break
                if result == -1:
                    raise ctypes.WinError(ctypes.get_last_error())
        except BaseException as exc:
            self._startup_error = exc
            self._ready.set()
        finally:
            if self._hook:
                user32.UnhookWindowsHookEx(self._hook)
                self._hook = None
            self._thread_id = None

    def _hook_callback(self, code: int, w_param: int, l_param: int) -> int:
        if code < HC_ACTION:
            return user32.CallNextHookEx(self._hook, code, w_param, l_param)

        try:
            data = ctypes.cast(l_param, ctypes.POINTER(KBDLLHOOKSTRUCT)).contents
            injected = bool(data.flags & LLKHF_INJECTED) or data.dwExtraInfo == INJECTION_MARKER
            event = KeyEvent(
                vk_code=data.vkCode,
                is_key_down=not bool(data.flags & LLKHF_UP),
                injected=injected,
            )
            result = self._router.handle(event)
            if result.edit is not None:
                try:
                    self._sender.send(
                        text=result.edit.text,
                        replace_previous=result.edit.replace_previous,
                    )
                except BaseException as exc:
                    self._callback_error = exc
                    self._router.reset_sequence()
            if result.suppress:
                return 1
        except BaseException as exc:
            self._callback_error = exc

        return user32.CallNextHookEx(self._hook, code, w_param, l_param)
```

Windows 전용 경계다. `WH_KEYBOARD_LL` callback은 설치 thread로 전달되므로 그 thread가 message loop를 계속 돌려야 한다. callback reference를 인스턴스에 보관해 garbage collection을 막고, 종료 시 반드시 `UnhookWindowsHookEx`를 호출한다.

callback은 가능한 짧게 끝내야 한다. Microsoft는 timeout 시 Windows 7 이상에서 hook이 조용히 제거될 수 있다고 경고한다. 이 MVP의 callback은 작은 상태 판정과 한 번의 `SendInput`만 수행하며 파일 I/O나 network 작업을 하지 않는다.

### 9.9 `src/french_accent_input/single_instance.py`

```python
from __future__ import annotations

import ctypes
from ctypes import wintypes

from .config import MUTEX_NAME

ERROR_ALREADY_EXISTS = 183

kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
kernel32.CreateMutexW.argtypes = (wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR)
kernel32.CreateMutexW.restype = wintypes.HANDLE
kernel32.CloseHandle.argtypes = (wintypes.HANDLE,)
kernel32.CloseHandle.restype = wintypes.BOOL


class SingleInstance:
    def __init__(self) -> None:
        self._handle: wintypes.HANDLE | None = None

    def acquire(self) -> bool:
        handle = kernel32.CreateMutexW(None, False, MUTEX_NAME)
        error_code = ctypes.get_last_error()
        if not handle:
            raise ctypes.WinError(error_code)
        if error_code == ERROR_ALREADY_EXISTS:
            kernel32.CloseHandle(handle)
            return False
        self._handle = handle
        return True

    def release(self) -> None:
        if self._handle:
            kernel32.CloseHandle(self._handle)
            self._handle = None
```

`Local\` mutex는 현재 로그인 session 안에서 중복 실행을 막는다. 같은 이름은 installer의 `AppMutex`에도 사용해 실행 중 업그레이드·제거를 차단한다.

### 9.10 `src/french_accent_input/resources.py`

```python
from __future__ import annotations

import sys
from pathlib import Path


def resource_path(relative_path: str) -> Path:
    if getattr(sys, "frozen", False):
        base = Path(sys._MEIPASS)
    else:
        base = Path(__file__).resolve().parents[2]
    return base / relative_path
```

개발 중에는 프로젝트 root, PyInstaller 실행 중에는 임시 bundle root에서 `assets/app.ico`를 찾는다.

### 9.11 `src/french_accent_input/tray.py`

```python
from __future__ import annotations

from collections.abc import Callable

import pystray
from PIL import Image

from .config import APP_NAME
from .resources import resource_path


class TrayApplication:
    def __init__(self, on_exit: Callable[[], None]) -> None:
        self._on_exit = on_exit
        self._icon: pystray.Icon | None = None

    def run(self) -> None:
        image = Image.open(resource_path("assets/app.ico")).convert("RGBA")
        menu = pystray.Menu(pystray.MenuItem("종료", self._exit))
        self._icon = pystray.Icon("FrenchAccentInput", image, APP_NAME, menu)
        self._icon.run()

    def _exit(self, icon: pystray.Icon, item: pystray.MenuItem) -> None:
        self._on_exit()
        icon.stop()
```

tray는 상태 표시와 종료만 담당한다. 입력 내용, 사용 횟수, 활성 앱 이름을 수집하지 않는다. `pystray` 0.19.5는 Windows backend를 제공하지만 2023년 이후 정식 릴리스가 없으므로 Windows 11 수동 검증이 필요하다.

### 9.12 `src/french_accent_input/app.py`

```python
from __future__ import annotations

import ctypes
import sys

from .config import APP_NAME
from .single_instance import SingleInstance
from .tray import TrayApplication
from .windows_hook import KeyboardHook

MB_ICONERROR = 0x10
MB_ICONINFORMATION = 0x40


def show_message(text: str, flags: int) -> None:
    ctypes.windll.user32.MessageBoxW(None, text, APP_NAME, flags)


def main() -> int:
    if sys.platform != "win32":
        raise RuntimeError("French Accent Input supports Windows only.")

    instance = SingleInstance()
    if not instance.acquire():
        show_message("French Accent Input이 이미 실행 중입니다.", MB_ICONINFORMATION)
        return 0

    hook = KeyboardHook()
    try:
        hook.start()
        tray = TrayApplication(on_exit=hook.stop)
        tray.run()
        return 0
    except BaseException as exc:
        show_message(f"프로그램을 시작하지 못했습니다.\n\n{exc}", MB_ICONERROR)
        return 1
    finally:
        hook.stop()
        instance.release()
```

application lifecycle을 조립한다. windowed exe에는 console이 없으므로 중복 실행과 startup 실패만 MessageBox로 알린다. 키 입력이나 입력 문자열은 log로 남기지 않는다.

### 9.13 `src/french_accent_input/__main__.py`

```python
from .app import main

raise SystemExit(main())
```

package를 module로 실행할 때의 진입점이다.

### 9.14 `launcher.py`

```python
from french_accent_input.app import main

raise SystemExit(main())
```

개발 실행과 PyInstaller가 함께 사용하는 root 진입점이다. package 내부 파일을 직접 script로 실행해 relative import가 깨지는 일을 피한다.

### 9.15 `tools/create_icon.py`

```python
from pathlib import Path

from PIL import Image, ImageDraw


def main() -> None:
    size = 256
    image = Image.new("RGBA", (size, size), "#1E3A8A")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((20, 20, 236, 236), radius=48, fill="#2563EB")
    draw.ellipse((58, 76, 198, 206), fill="white")
    draw.ellipse((88, 102, 176, 180), fill="#2563EB")
    draw.rectangle((72, 128, 190, 151), fill="white")
    draw.polygon(((137, 68), (174, 35), (190, 52), (149, 78)), fill="#FDE68A")

    output = Path(__file__).resolve().parents[1] / "assets" / "app.ico"
    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output, format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (256, 256)])
    print(output)


if __name__ == "__main__":
    main()
```

font dependency 없이 `e`와 accent를 연상시키는 임시 vector-like 도형을 `.ico`로 만든다. 정식 브랜드 아이콘으로 바꿀 때도 파일명과 경로를 유지하면 spec과 installer를 수정할 필요가 없다.

생성한다.

```powershell
python tools\create_icon.py
Get-Item assets\app.ico
```

## 10. 자동 테스트 작성

### 10.1 `tests/test_state_machine.py`

```python
import pytest

from french_accent_input.config import ACCENT_SEQUENCES
from french_accent_input.state_machine import AccentStateMachine


@pytest.mark.parametrize(
    ("key", "expected"),
    [
        ("e", ["é", "è", "ê", "ë", "é"]),
        ("u", ["ù", "û", "ü", "ù"]),
        ("a", ["à", "â", "æ", "à"]),
        ("i", ["ï", "î", "ï"]),
        ("o", ["ô", "œ", "ô"]),
    ],
)
def test_multi_character_keys_cycle_and_replace(key, expected):
    machine = AccentStateMachine(ACCENT_SEQUENCES)

    edits = [machine.press(key) for _ in expected]

    assert [edit.text for edit in edits] == expected
    assert edits[0].replace_previous is False
    assert all(edit.replace_previous for edit in edits[1:])


@pytest.mark.parametrize(("key", "character"), [("y", "ÿ"), ("c", "ç")])
def test_single_character_keys_always_append(key, character):
    machine = AccentStateMachine(ACCENT_SEQUENCES)

    edits = [machine.press(key) for _ in range(3)]

    assert [edit.text for edit in edits] == [character, character, character]
    assert not any(edit.replace_previous for edit in edits)


def test_changing_supported_key_confirms_previous_character():
    machine = AccentStateMachine(ACCENT_SEQUENCES)

    first = machine.press("e")
    second = machine.press("a")

    assert (first.text, first.replace_previous) == ("é", False)
    assert (second.text, second.replace_previous) == ("à", False)


def test_reset_starts_a_new_sequence():
    machine = AccentStateMachine(ACCENT_SEQUENCES)
    machine.press("e")
    machine.press("e")

    machine.reset()

    assert machine.press("e").text == "é"


def test_unsupported_key_is_rejected():
    machine = AccentStateMachine(ACCENT_SEQUENCES)

    with pytest.raises(KeyError):
        machine.press("z")


def test_empty_sequence_is_rejected():
    with pytest.raises(ValueError):
        AccentStateMachine({"e": []})
```

문자 순환, wrap-around, 단일 문자 추가, 다른 키 전환, reset, 잘못된 설정을 검증한다. 이 테스트는 Windows hook 없이 실행된다.

### 10.2 `tests/test_routing.py`

```python
from french_accent_input.routing import (
    VK_F4,
    VK_LCONTROL,
    VK_LMENU,
    VK_RMENU,
    VK_TAB,
    KeyEvent,
    KeyEventRouter,
)


def down(vk_code, injected=False):
    return KeyEvent(vk_code=vk_code, is_key_down=True, injected=injected)


def up(vk_code, injected=False):
    return KeyEvent(vk_code=vk_code, is_key_down=False, injected=injected)


def tap(router, vk_code):
    pressed = router.handle(down(vk_code))
    released = router.handle(up(vk_code))
    return pressed, released


def test_left_alt_and_e_cycles_after_physical_keyup():
    router = KeyEventRouter()
    assert router.handle(down(VK_LMENU)).suppress is False

    first_down = router.handle(down(ord("E")))
    repeat_down = router.handle(down(ord("E")))
    first_up = router.handle(up(ord("E")))
    second_down, second_up = tap(router, ord("E"))

    assert (first_down.suppress, first_down.edit.text) == (True, "é")
    assert (repeat_down.suppress, repeat_down.edit) == (True, None)
    assert first_up.suppress is True
    assert (second_down.suppress, second_down.edit.text) == (True, "è")
    assert second_down.edit.replace_previous is True
    assert second_up.suppress is True


def test_y_and_c_repeat_by_appending():
    router = KeyEventRouter()
    router.handle(down(VK_LMENU))

    for vk_code, expected in [(ord("Y"), "ÿ"), (ord("Y"), "ÿ"), (ord("C"), "ç")]:
        pressed, released = tap(router, vk_code)
        assert pressed.edit.text == expected
        assert pressed.edit.replace_previous is False
        assert released.suppress is True


def test_switching_from_e_to_a_appends_new_character():
    router = KeyEventRouter()
    router.handle(down(VK_LMENU))

    e_down, _ = tap(router, ord("E"))
    a_down, _ = tap(router, ord("A"))

    assert e_down.edit.text == "é"
    assert (a_down.edit.text, a_down.edit.replace_previous) == ("à", False)


def test_alt_release_resets_cycle_even_if_letter_keyup_is_late():
    router = KeyEventRouter()
    router.handle(down(VK_LMENU))
    router.handle(down(ord("E")))
    router.handle(up(VK_LMENU))

    assert router.handle(up(ord("E"))).suppress is True
    router.handle(down(VK_LMENU))
    next_press, _ = tap(router, ord("E"))
    assert next_press.edit.text == "é"


def test_right_alt_does_not_activate_input():
    router = KeyEventRouter()
    router.handle(down(VK_RMENU))

    result = router.handle(down(ord("E")))

    assert (result.suppress, result.edit) == (False, None)


def test_ctrl_alt_combination_passes_through():
    router = KeyEventRouter()
    router.handle(down(VK_LCONTROL))
    router.handle(down(VK_LMENU))

    result = router.handle(down(ord("C")))

    assert (result.suppress, result.edit) == (False, None)


def test_alt_tab_and_alt_f4_pass_through():
    router = KeyEventRouter()
    router.handle(down(VK_LMENU))

    assert router.handle(down(VK_TAB)).suppress is False
    assert router.handle(down(VK_F4)).suppress is False


def test_unsupported_key_confirms_current_sequence():
    router = KeyEventRouter()
    router.handle(down(VK_LMENU))
    tap(router, ord("E"))

    assert router.handle(down(ord("Z"))).suppress is False
    restarted, _ = tap(router, ord("E"))
    assert restarted.edit.text == "é"
    assert restarted.edit.replace_previous is False


def test_injected_input_is_never_processed_or_used_as_modifier_state():
    router = KeyEventRouter()

    assert router.handle(down(VK_LMENU, injected=True)).suppress is False
    result = router.handle(down(ord("E"), injected=True))

    assert (result.suppress, result.edit) == (False, None)
    physical_e = router.handle(down(ord("E")))
    assert physical_e.suppress is False
```

modifier 비간섭, 자동 repeat, Alt를 먼저 놓는 순서, 다른 키 전환, injected 재귀 차단을 순수 로직으로 검증한다. `Ctrl+A/C/V`도 같은 Ctrl 차단 조건을 사용하므로 `Ctrl+C` 대표 사례와 수동 시험을 함께 둔다.

### 10.3 `tests/test_windows_input.py`

```python
from french_accent_input.windows_input import utf16_code_units


def test_bmp_french_character_is_one_utf16_unit():
    assert utf16_code_units("œ") == [0x0153]


def test_supplementary_character_is_surrogate_pair():
    assert utf16_code_units("😀") == [0xD83D, 0xDE00]
```

현재 MVP 문자는 모두 BMP 한 unit이지만 helper가 Windows Unicode 입력의 일반적인 surrogate pair도 올바르게 만든다는 정적 단위 검증이다. 실제 `SendInput` 성공을 뜻하지 않는다.

## 11. 개발 실행·종료·재시작

PowerShell, 프로젝트 root에서 실행한다.

```powershell
.\.venv\Scripts\Activate.ps1
python tools\create_icon.py
python launcher.py
```

console 창은 개발 실행 동안 열려 있다. system tray의 파란 아이콘을 우클릭하고 `종료`를 누르면 hook thread와 프로그램이 끝난다. 수정 후에는 반드시 종료하고 다시 `python launcher.py`를 실행한다. 두 번 실행하면 두 번째 instance는 안내창만 띄우고 종료한다.

## 12. 자동 테스트와 예상 결과

```powershell
python -m pytest -q
```

예상 결과 형식:

```text
22 passed
```

정확한 시간은 PC마다 다르다. 통과 개수는 테스트를 추가하면 늘어난다. 실제 판정 기준은 exit code `0`과 failure `0`이다.

문법과 import를 별도로 확인한다.

```powershell
python -m compileall -q launcher.py src tests tools
python -c "from french_accent_input.app import main; print('IMPORT_OK')"
```

`IMPORT_OK`는 module import 증거일 뿐 hook 설치 성공 증거가 아니다.

## 13. 수동 입력 검증

### 13.1 공통 준비

1. Windows 11에서 입력기를 일반 권한으로 실행한다.
2. Notepad, browser의 빈 text field, VS Code의 새 일반 text file을 각각 연다.
3. 각 앱에서 영어 입력 상태와 한글 IME 상태를 따로 시험한다.
4. 한글 조합 중이 아닌 빈 줄에서 시작한다.

### 13.2 핵심 시나리오

| 시나리오 | 조작 | 예상 결과 |
|---|---|---|
| e 순환 | 왼쪽 Alt 유지, `e`를 눌렀다 놓기 5회 | `é → è → ê → ë → é`, 최종 한 글자 |
| u 순환 | 같은 방식으로 `u` 4회 | 최종 `ù` 한 글자 |
| 단일 문자 | 왼쪽 Alt 유지, `y` 3회 | `ÿÿÿ` |
| 단일 문자 | 왼쪽 Alt 유지, `c` 3회 | `ççç` |
| 키 전환 | 왼쪽 Alt 유지, `e` 후 `a` | `éà` |
| Alt 선해제 | `Alt+e` 후 `e`보다 Alt를 먼저 놓음 | `é` 유지, 다음 Alt session은 다시 `é`부터 |
| 빠른 연타 | `e`를 빠르게 눌렀다 놓기 반복 | 빠짐없이 순환, crash 없음 |
| 자동 반복 | 왼쪽 Alt와 `e`를 누른 채 유지 | keyup 전에는 최초 1회만 처리 |

### 13.3 비간섭 시나리오

| 조작 | 예상 결과 |
|---|---|
| `Ctrl+A`, `Ctrl+C`, `Ctrl+V` | 기존 선택·복사·붙여넣기 동작 |
| `Alt+Tab` | 앱 전환 |
| `Alt+F4` | 현재 앱의 정상 닫기 동작 |
| 오른쪽 Alt+`e` | 입력기가 가로채지 않음 |
| AltGr 조합 | 입력기가 가로채지 않음 |
| 왼쪽 Alt+`z` | 기존 Windows/app 동작을 통과 |

왼쪽 Alt keydown 자체를 통과시키는 설계 때문에 일부 앱의 menu focus 표시가 잠깐 바뀔 수 있다. 핵심 입력과 단축키가 정상이어도 앱별 menu 동작은 따로 기록한다.

### 13.4 IME와 권한 경계

- **영어 입력 상태**: 일반 Win32/Chromium/Electron text field에서 가장 예측 가능한 기준 경로다.
- **한글 IME 상태, 조합 없음**: `KEYEVENTF_UNICODE`가 직접 문자를 보내지만 앱과 text service별 수동 확인이 필요하다.
- **한글 조합 중**: Backspace가 IME preedit를 수정할 수 있어 “직전 출력 문자 교체”를 보장하지 않는다. 먼저 조합을 확정하고 사용한다.
- **관리자 권한 앱**: Microsoft `SendInput`은 UIPI 때문에 같거나 낮은 integrity level에만 주입할 수 있다. 일반 권한 입력기에서 관리자 권한 앱으로 문자가 안 들어가는 것은 버그로 단정할 수 없다. 입력기를 관리자 권한으로 상시 실행하는 것은 공격 표면을 늘리므로 기본 해법으로 권장하지 않는다.
- **보안 입력창·게임·원격 환경**: hook 또는 synthetic input을 차단할 수 있고 지원 범위가 아니다.

## 14. README와 라이선스

### 14.1 `README.md`

```markdown
# French Accent Input

Windows 11의 한국어·영어 QWERTY 환경을 유지하면서 왼쪽 Alt와 영문 키로 프랑스어 악상 문자를 입력하는 Python desktop utility입니다.

## 만든 이유

불어불문학을 전공할 때 프랑스어 AZERTY와 물리 QWERTY 배열 차이 때문에 입력 전환이 불편했습니다. TypeIt의 반복 Alt 입력 경험에서 아이디어를 얻어, 현재는 Python과 Windows API를 학습한 결과물로 독자 구현했습니다. TypeIt의 source code는 사용하지 않았습니다.

## 사용법

- 왼쪽 Alt+E: `é → è → ê → ë → é`
- 왼쪽 Alt+U: `ù → û → ü → ù`
- 왼쪽 Alt+A: `à → â → æ → à`
- 왼쪽 Alt+I: `ï → î → ï`
- 왼쪽 Alt+O: `ô → œ → ô`
- 왼쪽 Alt+Y 반복: `ÿÿÿ`
- 왼쪽 Alt+C 반복: `ççç`
- 종료: system tray 아이콘 우클릭 → `종료`

## 설치

GitHub Releases에서 `FrenchAccentInput-Setup-1.0.0.exe`를 내려받아 실행합니다. 이 프로젝트의 초기 무료 배포본은 code-signing certificate가 없으므로 Microsoft Defender SmartScreen 경고가 나타날 수 있습니다. 출처와 release checksum을 확인한 뒤 신뢰할 때만 실행하세요.

## 기술

- Python 3.14
- `ctypes` 기반 `WH_KEYBOARD_LL`, `SendInput`
- 순수 Python 상태 머신과 event router
- pytest
- PyInstaller onedir
- Inno Setup 사용자별 installer

## 개인정보와 보안

이 프로그램은 키 입력 내용, 활성 창 제목, 사용 횟수를 파일이나 network에 기록하지 않습니다. Windows가 전달한 event 중 고정된 지원 키 조합만 판정합니다. 관리자 권한 앱, 보안 입력창, 게임, remote desktop은 지원을 보장하지 않습니다.

## 개발

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e '.[dev]'
python tools\create_icon.py
python -m pytest -q
python launcher.py
```

## 빌드

```powershell
python -m PyInstaller --clean --noconfirm FrenchAccentInput.spec
```

## 라이선스

프로젝트 source code는 MIT License입니다. 배포 binary에는 각 dependency의 license가 별도로 적용됩니다.
```

README는 전공 배경을 과장된 경력 주장으로 만들지 않고 문제 발견, 기술 선택, 검증 범위로 연결한다.

### 14.2 `LICENSE`

```text
MIT License

Copyright (c) 2026 French Accent Input contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

프로젝트 자체는 MIT로 공개한다. Python은 PSF License, Pillow는 MIT-CMU, pystray는 LGPL-3.0, PyInstaller는 GPL-2.0-or-later with Bootloader Exception, pytest는 MIT다. 배포 전 dependency license 원문과 고지 의무를 다시 확인한다. PyInstaller의 bootloader exception은 생성한 앱을 배포할 수 있게 하지만 dependency license를 없애지는 않는다.

## 15. PyInstaller exe 빌드

### 15.1 `FrenchAccentInput.spec`

```python
from pathlib import Path

from PyInstaller.utils.hooks import collect_submodules

project_root = Path(SPECPATH)

analysis = Analysis(
    [str(project_root / "launcher.py")],
    pathex=[str(project_root / "src")],
    binaries=[],
    datas=[(str(project_root / "assets" / "app.ico"), "assets")],
    hiddenimports=collect_submodules("pystray"),
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

python_archive = PYZ(analysis.pure)

executable = EXE(
    python_archive,
    analysis.scripts,
    [],
    exclude_binaries=True,
    name="FrenchAccentInput",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    icon=str(project_root / "assets" / "app.ico"),
)

bundle = COLLECT(
    executable,
    analysis.binaries,
    analysis.datas,
    strip=False,
    upx=False,
    name="FrenchAccentInput",
)
```

`console=False`는 background utility에 console 창이 붙지 않게 한다. `COLLECT`를 사용하는 onedir 방식은 onefile보다 파일 수는 많지만 startup extraction이 없고 installer가 전체 폴더를 관리하므로 초보자가 문제를 추적하기 쉽다. Windows binary는 Windows에서 빌드해야 하며 PyInstaller는 cross-compiler가 아니다.

### 15.2 빌드와 정적 확인

```powershell
Set-Location 'D:\Projects\french-accent-input'
.\.venv\Scripts\Activate.ps1
python -m pytest -q
python tools\create_icon.py
python -m PyInstaller --clean --noconfirm FrenchAccentInput.spec
Get-ChildItem -Recurse dist\FrenchAccentInput
```

`dist\FrenchAccentInput\FrenchAccentInput.exe`와 `_internal` 폴더가 있어야 한다. 실행한다.

```powershell
Start-Process -FilePath '.\dist\FrenchAccentInput\FrenchAccentInput.exe'
```

system tray 표시, 중복 실행, 13장의 수동 입력 시나리오를 다시 확인한다. Task Manager에서 process가 하나인지 확인하고 tray 메뉴로 종료한다. exe 파일이 생겼다는 사실만으로 전역 입력 성공을 주장하지 않는다.

## 16. 무료 installer 선택

| 도구 | 장점 | 비용·복잡도 | 판단 |
|---|---|---|---|
| Inno Setup 6.7.3 | 단일 script, Start Menu, per-user 설치, uninstall, upgrade log, 단일 setup exe | Windows 전용이며 MSI가 아님; 상업 사용은 최신 license 정책 재확인 필요 | **개인 무료 공개 MVP 선택** |
| WiX Toolset | Windows Installer MSI/Burn, 정교한 enterprise 배포 | .NET SDK와 component/product model 학습 필요, 현재 maintenance fee 정책도 검토 필요 | 후속 enterprise 선택 |

2026-08-15 기준 Inno Setup 공식 download page의 안정 6 계열은 6.7.3이다. 7 계열도 존재하지만 이 프로젝트에 필요한 기능은 6.7.3으로 충분하고 script가 단순하다. 개인 비상업 포트폴리오에서 installer 생성 자체는 무료로 시작할 수 있지만, 사용 목적이 상업적으로 바뀌면 Inno Setup의 당시 license·구매 정책을 다시 확인한다.

### 16.1 `installer/FrenchAccentInput.iss`

```ini
#define MyAppName "French Accent Input"
#define MyAppVersion "1.0.0"
#define MyAppExeName "FrenchAccentInput.exe"
#define MyAppMutex "Local\FrenchAccentInput-7E26B9E1-1AE4-4B19-AB88-6DF8CC1B8A6A"

[Setup]
AppId={{7E26B9E1-1AE4-4B19-AB88-6DF8CC1B8A6A}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher=French Accent Input contributors
DefaultDirName={localappdata}\Programs\FrenchAccentInput
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=no
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
MinVersion=10.0.22000
OutputDir=..\installer-dist
OutputBaseFilename=FrenchAccentInput-Setup-{#MyAppVersion}
SetupIconFile=..\assets\app.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
RestartApplications=no
CreateUninstallRegKey=yes
Uninstallable=yes
AppMutex={#MyAppMutex}
VersionInfoVersion=1.0.0.0
VersionInfoProductName={#MyAppName}
VersionInfoProductVersion={#MyAppVersion}

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[InstallDelete]
Type: files; Name: "{app}\{#MyAppExeName}"
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "..\dist\FrenchAccentInput\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"
Name: "{group}\Uninstall {#MyAppName}"; Filename: "{uninstallexe}"

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch {#MyAppName}"; Flags: nowait postinstall skipifsilent
```

이 script는 관리자 권한을 요청하지 않는 사용자별 설치다. `{localappdata}\Programs`와 현재 사용자의 Start Menu를 사용하며, Inno Setup의 기본 uninstall log와 registry entry를 만든다.

`AppId`를 버전마다 바꾸지 않아야 upgrade가 같은 제품으로 이어진다. `[InstallDelete]`는 새 onedir bundle을 복사하기 전 과거 exe와 `_internal`만 지워 stale 파일을 막는다. installer와 uninstaller는 앱의 named mutex가 있으면 실행 중이라고 안내하므로 tray에서 먼저 종료한다.

### 16.2 Inno Setup 설치와 compile

일반 PowerShell에서 공식 winget package를 설치한다. 이 명령은 PC에 software를 설치하므로 직접 실행 여부를 확인한 뒤 사용한다.

```powershell
winget install --id JRSoftware.InnoSetup -e -s winget -i
```

새 PowerShell을 열고 project root에서 compiler 경로를 확인한다.

```powershell
$Iscc = Join-Path ${env:ProgramFiles(x86)} 'Inno Setup 6\ISCC.exe'
Test-Path $Iscc
& $Iscc 'installer\FrenchAccentInput.iss'
Get-Item 'installer-dist\FrenchAccentInput-Setup-1.0.0.exe'
```

`Test-Path`가 `False`면 실제 Inno Setup 설치 위치에서 `ISCC.exe`를 찾아 `$Iscc` 값만 고친다.

## 17. 설치·업그레이드·제거 검증

### 17.1 새 설치

1. 기존 개발 실행을 tray에서 종료한다.
2. `installer-dist\FrenchAccentInput-Setup-1.0.0.exe`를 실행한다.
3. 기본 사용자별 경로로 설치한다.
4. Start Menu에서 `French Accent Input`을 실행한다.
5. 핵심·비간섭 수동 시험을 반복한다.
6. Windows 11 `설정 → 앱 → 설치된 앱`에서 이름과 버전 `1.0.0`을 확인한다.

설치 성공은 파일 복사, Start Menu, 실행, uninstall 등록이 확인된 상태다. SmartScreen 무경고와는 다른 주장이다.

### 17.2 Installed apps가 보이는 이유

Windows는 uninstall registry 정보의 `DisplayName`, `DisplayVersion`, `Publisher`, `UninstallString` 등을 사용해 앱 목록과 제거 동작을 구성한다. per-machine 설치는 보통 `HKLM\Software\Microsoft\Windows\CurrentVersion\Uninstall`, per-user 설치는 현재 사용자 문맥의 대응 `HKCU` 위치를 사용한다.

이 프로젝트는 registry를 Python에서 직접 쓰지 않는다. `CreateUninstallRegKey=yes`, `Uninstallable=yes`, 고정 `AppId`를 가진 Inno Setup이 사용자별 uninstall entry와 `unins000.exe`를 관리한다. 직접 registry를 중복 작성하면 제거 시 orphan entry가 생길 수 있으므로 하지 않는다.

### 17.3 업그레이드

1. source의 `__version__`, `pyproject.toml`, Inno Setup의 `MyAppVersion`, `VersionInfoVersion`, output 이름을 `1.1.0`으로 함께 올린다.
2. test → PyInstaller → Inno Setup 순서로 다시 build한다.
3. 실행 중 앱을 tray에서 종료한다.
4. 기존 1.0.0을 제거하지 않고 1.1.0 installer를 같은 사용자로 실행한다.
5. 설치 경로가 그대로이고 앱 목록 버전이 1.1.0인지 확인한다.
6. 입력 시험과 uninstall을 다시 수행한다.

같은 `AppId`가 upgrade lineage를 유지한다. 사용자별 설치본 위에 관리자 권한 per-machine 설치본을 섞지 않는다.

### 17.4 제거

1. tray에서 앱을 종료한다.
2. `설정 → 앱 → 설치된 앱 → French Accent Input → 제거`를 누른다.
3. `%LOCALAPPDATA%\Programs\FrenchAccentInput`과 Start Menu shortcut이 제거됐는지 확인한다.
4. 앱 목록에서 entry가 사라졌는지 확인한다.
5. 사용자가 별도로 만든 source repository와 installer download는 제거 대상이 아님을 구분한다.

## 18. 실행 파일만 배포할 때와 installer 배포

| 방식 | 장점 | 한계 |
|---|---|---|
| `dist\FrenchAccentInput` 폴더 zip | installer 없이 portable 시험 가능 | Start Menu, Installed apps, 표준 uninstall, upgrade 흐름 없음 |
| Inno Setup installer exe | 설치 위치·shortcut·uninstall·upgrade를 일관되게 관리 | 별도 build 단계, unsigned SmartScreen 가능 |

portfolio release의 기본 asset은 installer로 하고, 문제 진단용 portable zip은 필요할 때만 별도 이름으로 제공한다.

## 19. 코드 서명과 SmartScreen

- **무료 배포**는 GitHub Release에 파일을 무료로 올린다는 뜻이다.
- **code signing**은 인증된 publisher가 private key로 binary에 서명해 변조 여부와 publisher identity를 검증하게 하는 별도 절차다.
- unsigned installer도 설치·제거 기능은 정상일 수 있지만 SmartScreen에서 “Windows protected your PC” 경고가 나타날 수 있다.
- Microsoft의 2026 SmartScreen 문서는 unsigned 파일이 release마다 hash reputation을 처음부터 쌓는다고 설명한다.
- 유효한 OV/EV 인증서로 서명해도 새 binary가 곧바로 무경고라고 보장되지 않는다. EV도 더 이상 첫 다운로드 경고를 자동 우회하지 않는다.
- self-signed certificate는 일반 사용자 PC에서 공인 publisher 신뢰를 제공하지 않는다.

초기 portfolio release에서는 unsigned임을 README와 release note에 투명하게 쓰고, source, tag, SHA-256 checksum을 함께 제공한다.

```powershell
Get-FileHash 'installer-dist\FrenchAccentInput-Setup-1.0.0.exe' -Algorithm SHA256
```

code signing을 도입하면 PyInstaller exe와 최종 installer를 서명하고, 서명 후 파일을 다시 수정하지 않는다. 인증서 구매·Microsoft Artifact Signing·Store 배포는 MVP 이후 비용·신원 확인·CI 요구를 따로 평가한다.

## 20. GitHub 저장소와 무료 Release

아래는 방법만 제공하며 이 Wiki 작업에서 실제 저장소, commit, push, release를 만들지 않는다.

### 20.1 로컬 Git과 공개 저장소

```powershell
Set-Location 'D:\Projects\french-accent-input'
git init
git branch -M main
git add .
git status --short
git commit -m 'feat: add Windows French accent input MVP'
gh auth login
$GitHubUser = 'YOUR_GITHUB_USERNAME'
gh repo create "$GitHubUser/french-accent-input" --public --source=. --remote=origin --push
```

`YOUR_GITHUB_USERNAME`은 본인 계정명으로 바꾸는 유일한 사용자별 값이다. token을 source나 shell history에 직접 적지 않고 `gh auth login`을 사용한다.

### 20.2 tag, checksum, Release

```powershell
$Installer = 'installer-dist\FrenchAccentInput-Setup-1.0.0.exe'
$Hash = (Get-FileHash $Installer -Algorithm SHA256).Hash
"$Hash  FrenchAccentInput-Setup-1.0.0.exe" | Set-Content -Encoding ascii 'installer-dist\SHA256SUMS.txt'
git tag -a v1.0.0 -m 'French Accent Input 1.0.0'
git push origin main --tags
gh release create v1.0.0 $Installer 'installer-dist\SHA256SUMS.txt' --title 'French Accent Input 1.0.0' --notes 'Unsigned Windows 11 MVP. SmartScreen may warn; verify SHA256SUMS.txt before running.'
```

GitHub Release는 Git tag를 기준으로 source archive와 binary asset을 묶는다. 공개 전에는 installer를 새 Windows 11 user account 또는 VM에서 설치·실행·제거한 뒤 release를 draft로 검토하는 편이 안전하다.

## 21. 개인정보·보안·호환성 한계

- low-level hook은 모든 keyboard event 통지를 받으므로 keylogger로 오해받기 쉬운 민감한 기술이다. 코드는 고정 modifier와 7개 알파벳만 판정하고 내용·활성 창·timestamp를 저장하거나 전송하지 않는다.
- source 공개, 최소 dependency, 명확한 종료 메뉴, unsigned 고지, checksum 제공으로 검토 가능성을 높인다.
- `SendInput`은 UIPI를 우회하지 않는다. 보안 경계를 낮추거나 관리자 자동 실행을 요구하지 않는다.
- hook callback timeout, 다른 hook의 suppression, anti-cheat, protected desktop, UAC secure desktop, remote desktop에서 동작이 달라질 수 있다.
- 같은 앱 안에서 mouse로 caret을 옮긴 뒤 Alt를 계속 누른 채 같은 키를 누르면 “직전 입력 문자” 가정이 깨질 수 있다. MVP에서는 Alt를 놓아 sequence를 끝낸 뒤 caret을 옮긴다.
- IME composition 중 Backspace는 preedit에 영향을 줄 수 있다. composition 확정 후 사용한다.
- 왼쪽 Alt event 자체가 target에 전달되므로 앱 menu focus가 반응할 수 있다. 지원 문자와 필수 단축키별 수동 시험으로 판단한다.

## 22. 자주 발생할 오류

| 증상 | 원인 후보 | 확인·해결 |
|---|---|---|
| `py` command 없음 | Python Install Manager 미설치 | Python 공식 Windows 설치 안내로 3.14 설치 |
| activation 차단 | PowerShell execution policy | 현재 process scope만 `Bypass` 후 재시도 |
| tray icon 없음 | `assets/app.ico` 미생성 또는 Explorer tray overflow | icon 생성, 숨겨진 tray 영역, process 확인 |
| 두 번째 실행 안내만 표시 | named mutex가 이미 존재 | 기존 tray instance 종료 |
| 일반 앱은 되지만 관리자 앱은 안 됨 | UIPI | 정상 권한 경계로 기록; 기본 앱을 관리자 실행하지 않음 |
| 반복 시 Undo 발생 | Alt 임시 해제 event가 target에서 처리되지 않음 | Notepad/브라우저/VS Code별 기록, sender event 순서 확인 |
| 한글 조합이 깨짐 | IME preedit 상태에서 Backspace | 조합 확정 후 입력, 앱·IME 버전 기록 |
| shortcut이 깨짐 | modifier router 회귀 | pytest와 비간섭 수동 시험 재실행 |
| build exe에서 import 오류 | pystray dynamic backend 누락 | spec의 `collect_submodules("pystray")`, clean build 확인 |
| Inno compile source 없음 | PyInstaller build 전이거나 경로 불일치 | `dist\FrenchAccentInput` 확인 후 compile |
| Installed apps에 안 보임 | portable exe만 실행했거나 installer 실패 | Inno installer로 설치, uninstall entry 확인 |
| SmartScreen 경고 | unsigned 또는 reputation 부족 | 출처·checksum 검증, 서명과 경고를 별개로 설명 |

## 23. 포트폴리오 설명

### 문제

“AZERTY로 전환하면 물리 QWERTY와 배열이 달라지고, 자주 쓰는 프랑스어 악상 문자를 입력할 때 흐름이 끊겼습니다.”

### 선택

“전역 event suppression과 Unicode injection을 세밀하게 통제하려고 Python `ctypes`로 `WH_KEYBOARD_LL`과 `SendInput`을 연결했습니다. 편의 library보다 코드가 길지만 좌우 Alt, injected event, Backspace 교체를 직접 설명할 수 있습니다.”

### 검증

“순환 상태와 modifier routing은 OS와 분리해 pytest로 검증하고, Notepad·browser·VS Code, 영문·한글 IME, 기본 단축키를 수동 matrix로 확인하도록 설계했습니다.”

### 한계

“UIPI 때문에 관리자 앱 입력을 보장하지 않고, IME 조합 중·보안 입력창·game·remote environment는 범위 밖입니다. unsigned 무료 배포와 SmartScreen 무경고도 구분합니다.”

실제 구현·시험 전에는 “완성했다” 대신 “설계하고 가이드와 자동 검증 기반을 작성했다”라고 표현한다. 직접 구현 후에는 통과한 test와 실제 앱 matrix만 구체적으로 추가한다.

## 24. 다음 버전 후보

1. Shift/Caps Lock을 명시적으로 설계한 대문자 `À Â Æ Ç É È Ê Ë Î Ï Ô Œ Ù Û Ü Ÿ`
2. `’`, `« »`, `– —`, 좁은 줄바꿈 방지 공백 같은 프랑스어 typography mode
3. Alt를 오래 유지한 채 caret이 바뀌는 위험을 줄이는 foreground/caret guard
4. 시작 프로그램 등록을 installer task로 선택 제공
5. app별 compatibility report와 release 자동 build
6. 정식 icon, code signing, reproducible build와 SBOM

각 확장은 MVP test를 보존한 별도 version에서 추가한다. 대문자와 문장부호는 기존 sequence를 몰래 바꾸지 않고 opt-in mapping으로 둔다.

## 25. 최종 완료 체크리스트

### source와 test

- [ ] 모든 tree 경로에 이 가이드의 완전한 내용을 저장했다.
- [ ] `python -m pip check`가 통과했다.
- [ ] `python -m pytest -q`가 exit code 0이다.
- [ ] `compileall`과 `IMPORT_OK`를 확인했다.
- [ ] 실제 키 입력 내용이나 활성 창을 기록·전송하는 코드가 없다.

### Windows 동작

- [ ] e/u/a/i/o 순환과 y/c 반복 추가를 확인했다.
- [ ] 다른 지원 문자 전환과 Alt 선해제를 확인했다.
- [ ] auto-repeat과 빠른 연타에서 crash·폭주가 없다.
- [ ] Notepad, browser, VS Code에서 확인했다.
- [ ] 영어·한글 IME를 나눠 확인하고 조합 중 한계를 기록했다.
- [ ] Ctrl+A/C/V, Alt+Tab, Alt+F4, 오른쪽 Alt/AltGr가 기존대로다.
- [ ] 일반 권한과 관리자 권한 앱의 UIPI 차이를 기록했다.
- [ ] tray 종료 후 hook과 process가 남지 않는다.

### build와 installer

- [ ] clean PyInstaller onedir build가 생성됐다.
- [ ] exe를 직접 실행해 동일 수동 시험을 통과했다.
- [ ] Inno Setup compile이 installer exe를 만들었다.
- [ ] 새 설치, Start Menu, Installed apps 표시를 확인했다.
- [ ] 같은 `AppId` upgrade와 버전 표시를 확인했다.
- [ ] 제거 후 app folder, shortcut, app entry가 사라졌다.
- [ ] installer SHA-256을 생성했다.
- [ ] unsigned/SmartScreen 상태를 release note에 밝혔다.

### 공개

- [ ] README의 관찰·구현·실행 검증 주장을 구분했다.
- [ ] dependency license를 재확인했다.
- [ ] tag와 installer version이 일치한다.
- [ ] GitHub Release asset과 checksum을 새 PC/VM에서 확인했다.

## 26. AI 구현 인계

이 가이드는 실제 구현 specification이다.

- **target project root**: `D:\Projects\french-accent-input`
- **target OS/runtime**: Windows 11, 64-bit Python 3.14.6 개발 환경
- **fixed decisions**: 왼쪽 Alt만 사용, 고정 소문자 sequence, 다중 문자는 교체·순환, y/c는 추가, `ctypes` hook/`SendInput`, 순수 상태 머신·router, named mutex, 최소 tray, PyInstaller onedir, Inno Setup 6.7.3 per-user installer
- **optional decisions**: 정식 icon 디자인, GitHub username/repository URL, 후속 대문자·문장부호·startup option, code signing
- **non-goals**: 설정 UI, server, database, analytics, 관리자 자동 실행, 모든 앱·IME·game 보장
- **required automated validation**: `python -m pip check`, `python -m pytest -q`, `python -m compileall -q launcher.py src tests tools`, import check, clean PyInstaller build
- **required Windows validation**: 13장의 app·IME·shortcut matrix, exe 중복 실행·tray 종료, installer 새 설치·upgrade·제거·Installed apps
- **required account validation**: GitHub repo/tag/Release와 checksum upload는 사용자 계정에서 수행

구현 Agent는 이 문서를 먼저 다시 읽고 정확한 파일을 만든다. material conflict나 최신 version 변화가 있으면 조용히 코드를 바꾸지 말고 공식 근거, 영향, 최소 수정안을 먼저 보고한다. guide revision 요청이 없으면 이 Wiki 문서·index·log를 구현 편의에 맞춰 변경하지 않는다.

## 27. 공식 자료

- [TypeIt French](https://french.typeit.org/) — 직접 관찰한 반복 Alt 사용자 경험과 지원 문자
- [LowLevelKeyboardProc](https://learn.microsoft.com/en-us/windows/win32/winmsg/lowlevelkeyboardproc) — callback, suppression, message loop, timeout
- [SetWindowsHookExW](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-setwindowshookexw) — `WH_KEYBOARD_LL` 설치와 hook lifecycle
- [KBDLLHOOKSTRUCT](https://learn.microsoft.com/en-us/windows/win32/api/winuser/ns-winuser-kbdllhookstruct) — injected, Alt, keyup flags
- [SendInput](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-sendinput) — serial input와 UIPI
- [KEYBDINPUT](https://learn.microsoft.com/en-us/windows/win32/api/winuser/ns-winuser-keybdinput) — `KEYEVENTF_UNICODE`, `VK_PACKET`
- [Python 3.14 on Windows](https://docs.python.org/3/using/windows.html) — 설치와 지원 Windows
- [Python `ctypes`](https://docs.python.org/3/library/ctypes.html) — foreign function interface
- [PyInstaller 6.21 manual](https://pyinstaller.org/en/stable/) — Python 지원, Windows build, onedir/spec
- [Inno Setup](https://jrsoftware.org/isinfo.php)와 [6.7.3 download](https://jrsoftware.org/isdl.php) — 기능과 안정 release
- [Inno Setup `AppId`](https://jrsoftware.org/ishelp/topic_setup_appid.htm), [`AppMutex`](https://jrsoftware.org/ishelp/topic_setup_appmutex.htm), [non-admin mode](https://jrsoftware.org/ishelp/topic_admininstallmode.htm) — upgrade, 실행 중 설치 차단, HKCU 설치
- [Windows Add/Remove Programs](https://learn.microsoft.com/en-us/windows/win32/msi/configuring-add-remove-programs-with-windows-installer) — uninstall 정보와 per-user/per-machine 표시
- [SmartScreen reputation](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/smartscreen-reputation) — 서명·hash reputation·경고 경계
- [GitHub Releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases) — tag와 binary asset
- [Académie française의 대문자 악상](https://www.academie-francaise.fr/questions-de-langue) — 대문자 accent·tréma·cédille
- [AFNOR NF Z71-300 소개](https://www.afnor.org/actualites/clavier-francais-norme-volontaire-ecriture-francais/) — 프랑스어 ligature와 대문자 입력
- [Unicode CLDR French exemplar](https://raw.githubusercontent.com/unicode-org/cldr/main/common/main/fr.xml) — 현대 main·auxiliary 문자 범위
