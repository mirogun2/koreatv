# 한국 TV

태블릿을 가로로 두고 오른쪽에서 채널을 선택하세요. 영상 영역을 두 번 누르면 전체화면으로 바뀌고 한 번 더 누르면 목록으로 돌아옵니다. 처음에는 음소거 상태입니다. **소리 켜기**를 누르면 소리가 납니다. 선택한 채널은 같은 브라우저와 주소에서 다시 열 때 복원됩니다.

## PC에서 열기

폴더에 있는 `koreatv.html` 한 파일에 채널 배열, 스타일, 재생 코드가 들어 있습니다. 재생하려면 인터넷에 연결돼 있어야 합니다. 일부 외부 플레이어는 파일 주소에서 작동하지 않으므로 PC에서는 다음 명령을 권합니다.

```powershell
Set-Location -LiteralPath "$HOME\koreatv\pages"
py -3.13 -B -X utf8 scripts\refresh.py --serve
```

이 PC에서는 상위 폴더의 **한국TV열기.cmd**를 두 번 눌러도 됩니다. PC 전용 [시청 화면](http://127.0.0.1:8765/koreatv.html)이 열립니다. 종료할 때는 실행 창에서 Ctrl+C를 누릅니다. 시청 화면 이외의 파일은 제공하지 않습니다.

## 채널별 첫 검사 결과

2026년 12월 20일 한국 회선에서 PC용 Chrome으로 확인했습니다. 해외 접속과 실제 태블릿 재생은 확인하지 않았습니다. 이 표는 최초 확인 기록입니다. 갱신 뒤에는 [변경 기록](logs/refresh.log)과 HTML 상단의 채널 배열을 확인하세요.

| 채널명과 원본 | 직링크 사용 | 검증 결과 |
| --- | --- | --- |
| [EBS 1TV](https://tvgarden.world/tv/kr/IvsuFrM7fgKeFe) | 예 · HLS | HEAD·GET 200, M3U8 본문 및 Chrome 영상 재생 확인 |
| [EBS 2TV](https://tvgarden.world/tv/kr/mMfQkG8CWfVeNj) | 예 · HLS | HEAD·GET 200, M3U8 본문 및 Chrome 영상 재생 확인 |
| [HLCQ-DTV](https://tvgarden.world/tv/kr/GCDtsdmWOrJKEn) | 예 · HLS | HEAD·GET 200, M3U8 본문 및 Chrome 영상 재생 확인 |
| [HLDP-DTV](https://tvgarden.world/tv/kr/hI9SMCGhwuM1Tn) | 예 · HLS | HEAD·GET 200, M3U8 본문 및 Chrome 영상 재생 확인 |
| [TVCHOSUN JOY](https://tvgarden.world/tv/kr/qfMepn6hwcvIUS) | 아니요 · iframe | TV Garden에서 확인한 영상 전용 iframe으로 Chrome 재생 확인 |
| [tvN D ENT](https://tvgarden.world/tv/kr/ALMRp6hUXQ2Vmy) | 아니요 · iframe | TV Garden에서 확인한 영상 전용 iframe으로 Chrome 재생 확인 |
| [Yonhap News TV](https://tvgarden.world/tv/kr/Waq68sXpLCovwO) | 아니요 · 비활성 | TV Garden 원본에서 재생되나 독립 iframe에서 YouTube 오류 150 발생. 재검사 대상 |
| [어서와 한국은 처음이지](https://tvgarden.world/tv/kr/DtgYVbjB754i8Q) | 아니요 · iframe | TV Garden에서 확인한 영상 전용 iframe으로 Chrome 재생 확인 |

- 원문 `<title>`을 배열의 `title`에 보존했습니다. 8개 제목의 공통 접미사 ` - Watch South Korea TV Channel Free | tvgarden.world`만 떼어 낸 값이 고정 이름 `name`입니다. 영문 대소문자와 띄어쓰기를 유지합니다.
- [iptv-org 채널 정보](https://iptv-org.github.io/api/channels.json)에서 국가가 KR인 채널명을 정확히 대조한 뒤 [스트림 정보](https://iptv-org.github.io/api/streams.json)의 채널 ID를 연결합니다. 스트림 제목이 지역 방송사명으로 다르게 적힌 경우에도 채널 이름을 바꾸지 않습니다.
- 최초 직링크 후보는 curl로 HEAD·GET을 보내 응답과 HLS 본문을 확인했습니다. 직링크가 없는 네 채널은 원본에서 재생 중인 영상의 링크를 확인한 후 영상만 iframe으로 표시합니다. 회색 채널을 눌러도 목록에서 사라지지 않으며 **방송 없음**으로 표시됩니다. [YouTube 플레이어 오류 안내](https://developers.google.com/youtube/iframe_api_reference#onError)를 참고하세요.
- 화면 자체에 광고나 지구본을 넣지 않았습니다. 외부 영상의 자체 안내와 광고는 해당 제공자가 관리합니다. 직링크 재생 실패 시 또는 파일 주소로 iframe 채널을 열 때는 TV Garden 원본을 대신 표시하므로 그 사이트의 화면과 재생 버튼이 보일 수 있습니다. 이 경우 플레이어 안에서 재생을 눌러야 할 수 있습니다. 다른 도메인의 원본 페이지 내부 오류는 바깥 화면에서 모두 감지할 수 없습니다.

## 갱신과 검증

위의 폴더에서 실행합니다. 기본 검사는 Python 3.13과 curl로 동작합니다. 이 PC에는 iframe 영상 검사에 쓰는 Playwright와 Chromium이 있습니다.

```powershell
py -3.13 -B -X utf8 scripts\refresh.py
py -3.13 -B -X utf8 scripts\refresh.py --frames
py -3.13 -B -X utf8 -m unittest scripts.test_refresh
```

1. 모든 직링크에 HEAD를 보내 최종 200과 M3U8 또는 MPEG-TS 유형을 확인합니다. 실패하면 이름으로 후보를 찾고, 새 M3U8은 GET 본문도 검사합니다. 이어서 TV Garden 원본의 동영상 소스를 검사합니다. 광고용 video 태그는 무시합니다.
2. 교체하지 못한 직링크는 보존하고 `disabled`로 표시합니다. 다음 실행 때 원래 주소와 대체 주소를 다시 검사합니다. 처음부터 iframe으로 제공된 채널은 직링크가 없다는 이유로 제외하지 않습니다.
3. `--frames`는 TV Garden 재생 화면에서 현재 프로그램 링크를 다시 읽고 외부 iframe에서 실제 영상 재생을 검증합니다. 구조가 달라지면 그 채널만 건너뜁니다. 이 옵션 없이 실행하면 기존 iframe의 HTTP 상태만 확인하며 재생 불가 표시를 임의로 풀지 않습니다.
4. GitHub 실행 서버와 실제 시청 환경에서 외부 영상의 재생 결과가 다를 수 있습니다. 서버에서만 발생한 YouTube 오류 101·150이나 시간 초과는 기존 iframe의 HTTP 응답과 프레임 차단 설정을 다시 확인합니다. 이 검사를 통과하면 기존 활성 상태를 유지하고 재생 미확인으로 기록합니다. 영상이 삭제되거나 iframe이 차단되면 비활성화합니다.
5. 채널명과 순서는 고정됩니다. 주소나 활성 상태에 변화가 있을 때만 HTML을 교체하고 `logs/refresh.log`에 UTC 기준으로 변경 내용을 추가합니다. PC 직접 실행은 커밋하거나 푸시하지 않습니다.

## GitHub Actions

[refresh.yml](.github/workflows/refresh.yml)은 GitHub 저장소에 올라간 뒤 UTC 00:17, 06:17, 12:17, 18:17에 실행하도록 설정했습니다. 수동 실행은 Actions의 **Refresh Korea TV → Run workflow**를 사용합니다. `main`의 루트를 Pages 원본으로 사용하는 구성입니다. [index.md](index.md)는 Pages 루트에서 시청 파일로 이동시키는 안내 파일입니다.

HTML이 바뀔 때만 변경된 채널 이름을 영문 커밋 메시지에 넣고 HTML과 누적 로그를 푸시합니다. 기본 토큰으로 푸시하면 [Pages 빌드가 자동 시작되지 않으므로](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) 워크플로가 별도로 빌드를 요청합니다. 실행이 실패하면 로그를 14일간 아티팩트로 보관합니다. PC의 파일은 GitHub에서 자동 동기화되지 않습니다.

## 포함한 재생 코드

기본 HLS 재생을 지원하지 않는 브라우저를 위해 [hls.js](https://github.com/video-dev/hls.js) 1.7.5 경량판을 HTML 안에 넣었습니다. 소스 맵 참조를 제거했으며 원 저작권 고지와 Apache License 2.0 전문을 함께 포함했습니다.
