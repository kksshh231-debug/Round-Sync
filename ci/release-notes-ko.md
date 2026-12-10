# Round Sync 한국어판 (custom build)

이 릴리스는 [newhinton/Round-Sync](https://github.com/newhinton/Round-Sync) v2.5.6 (커밋 `bda00f8`)에
한국어 리소스(`values-ko`)를 전수 번역해 넣고, 이 저장소의 고정 키(`ci/roundsync-ko.keystore`)로
서명해 빌드한 개인용 APK입니다. 원본 앱과 기능은 같습니다.

## 포함된 변경
- `app/src/main/res/values-ko/strings.xml` — 문자열 538개, 복수형(plurals) 11개, 배열 1개 번역
- `safdav/src/main/res/values-ko/strings.xml` — SAF 어댑터 이름 번역
- 앱 안의 언어 선택 목록에 `ko-KR` 추가 (시스템 언어가 한국어면 자동 적용)
- 레이아웃에 하드코딩돼 있던 "Run on Failure" / "Run on Success" 라벨을 문자열 리소스로 빼서 번역
- 번역 검증 스크립트 `ci/verify-ko-strings.py` (포맷 지정자·이스케이프·누락 검사)를 CI에서 실행

## 설치
- `roundsync_v2.5.6-ko-oss-arm64-v8a-release.apk` — 갤럭시 등 arm64 기기용 (권장)
- `roundsync_v2.5.6-ko-oss-universal-release.apk` — 아키텍처를 모를 때

## 주의
- 패키지 이름은 원본과 같은 `de.felixnuesse.extract`입니다. 서명이 원본과 다르므로,
  공식 Round Sync(F-Droid·GitHub·Play 스토어)가 이미 설치돼 있으면 먼저 삭제해야 설치됩니다.
  삭제하면 앱 안의 원격 저장소·작업 설정도 함께 사라지므로, 공식 앱에서 설정을 내보낸 뒤 설치하세요.
- 이 저장소의 빌드는 모두 같은 키로 서명되므로, 앞으로 나올 이 저장소의 APK는 덮어쓰기 설치가 됩니다.
- Google Drive 같은 OAuth 원격 저장소는 원본 앱과 같은 방식으로 연결됩니다. 앱에 등록된
  OAuth 클라이언트를 그대로 쓰므로 별도 키 입력은 필요 없지만, Google 정책상 "확인되지 않은 앱"
  경고가 나올 수 있습니다. 그때는 고급 → 계속을 선택하세요.
- 앱 내 업데이트 확인은 원본 저장소(newhinton/Round-Sync)를 봅니다. 기본값은 꺼져 있습니다.
