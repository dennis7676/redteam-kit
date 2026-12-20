[English](README.en.md)

# Redteam Kit

계획, 지시서, 결과물을 내보내기 전에 다른 회사 모델에 반론과 대안을 요청하고, 각 반론을 어떻게 처리했는지 기록합니다. 검토자에게 보낼 지시서를 만들고, 답변의 인용을 원문과 대조한 뒤, 요청자가 결정할 쟁점만 따로 확인할 수 있습니다.

## 무엇이 나옵니까?

파일을 내보낼 때 원본이 사라지는 상황을 가정한 합성 예제입니다. 아래는 실제 출력입니다. 채택률 100%는 예제 반론 한 건을 채택한 결과입니다.

```text
Synthetic review | Export a copy
BRIEF.md | plan | reviewer: openai (no model call)
REDTEAM.md | 5 findings | 0 format or citation violations
PROCESSING.md | 4 decisions | 0 escalations
Ledger | 1 run | 1/1 objections adopted
Adoption: 100% | Capture: unmeasured
Temporary project and ledger removed.
```

<details>
<summary>검토자가 작성하는 다섯 표 예시</summary>

사본으로 내보낼 것을 권고합니다.

## 1. 반론과 대안

| 번호 | 대상 | 반론 | 근거 | 대안 | 나아지는 점 | 심각도 |
|---|---|---|---|---|---|---|
| R-01 | 내보내기 | 원본이 사라집니다. | goal.md:1 "Keep the original." | 사본을 저장하십시오. | 원본을 보존합니다. | 높음 |

## 2. 개선안

| 번호 | 대상 | 개선안 | 나아지는 점 |
|---|---|---|---|
| I-01 | 파일명 | 접미사를 추가하십시오. | 사본을 구분합니다. |

## 3. 첨언과 유지 권고

| 번호 | 대상 | 첨언 또는 유지할 이유 |
|---|---|---|
| N-01 | 배지 | 진행 상황을 확인할 수 있습니다. |

## 4. 포기 제안

| 번호 | 포기 대상 | 이유 | 잃는 것 | 레드팀 권고 |
|---|---|---|---|---|
| P-01 | 대화 상자 | plan.md:2 배지와 중복됩니다. | 세부 정보 | 제외하십시오. |

## 5. 양립 불가 선택지

| 번호 | 부딪히는 두 요구 | 선택지 | 레드팀 권고 |
|---|---|---|---|
| T-01 | 속도와 확인 | 바로 복사 또는 확인 후 복사 | 바로 복사를 권고합니다. |

</details>

작성자는 처리표에 네 건의 결정을 기록합니다. N-01은 권고대로 배지를 유지하므로 표에서 제외합니다.

| 번호 | 유형 | 심각도 | 처리 | 코드 | 근거확인 | 사유 | 반영위치 | 상정조건 | 선택지 | 레드팀권고 |
|---|---|---|---|---|---|---|---|---|---|---|
| R-01 | 반론 | 높음 | 채택 | - | 문서일치 | 1줄의 원본 보존 요구 | plan.md:1 | - | - | - |
| I-01 | 개선안 | - | 채택 | - | - | 이름 중복 예방 | plan.md:1 | - | - | - |
| P-01 | 포기 | - | 기각 | R4 | - | 범위 밖 | - | - | - | - |
| T-01 | 양립불가 | - | 채택 | - | - | 두 파일 보존 | plan.md:1 | - | - | - |

높음 반론을 채택했고 대화 상자와 목적 카드를 유지했으며 속도와 확인을 요청자가 모두 요구한 적이 없어 상정은 0건입니다.

## 30초 시작

예제는 임시 폴더에서 영어 자료와 원장을 사용한 뒤 정리합니다. 사용자 설정과 원장은 읽거나 변경하지 않습니다.

macOS 또는 Linux에서 Git과 Python 3.9 이상이 필요합니다. Python 표준 라이브러리만 사용합니다.

```sh
git clone https://github.com/dennis7676/redteam-kit.git
cd redteam-kit
python3 plugins/redteam-kit/scripts/main.py example
```

## 설치

**일반 복제**는 [30초 시작](#30초-시작)의 명령으로 끝납니다. 연습하려면 플러그인 설치를 건너뛰고 [한 회차 진행하기](#한-회차-진행하기)로 이동합니다.

**Claude Code 플러그인**을 사용하려면 Claude Code CLI가 필요합니다. 복제하지 않고 저장소 이름으로 등록할 수 있습니다. 복제한 폴더에서 등록하려면 첫 줄의 저장소 이름을 `./`로 바꿉니다.

```sh
claude plugin marketplace add dennis7676/redteam-kit
claude plugin install redteam-kit@redteam-kit-catalog
```

새 세션에서 `/redteam-kit:redteam-kit`을 입력하고 "계획서를 내보내기 전에 반론 받아"처럼 요청합니다.

두 Python 버전의 단위 시험, 예제 실행, 두 매니페스트 검사를 확인했습니다. Claude Code 2.1.353에서는 복제한 폴더에서 마켓플레이스를 등록하고 플러그인을 설치했습니다. 세션에서 스킬을 호출해 같은 예제 출력도 확인했습니다. 공개한 뒤에는 공개 저장소를 복제해 예제와 시험을 실행했고, 저장소 이름으로 마켓플레이스를 등록해 플러그인을 설치했습니다. 실제 검토 모델과의 자동 연결은 확인하지 않았습니다.

## 한 회차 진행하기

계획을 완성하면 plan, 지시서를 전달하기 직전에는 brief를 선택합니다. 화면과 사용 경험을 검토하려면 result, 선택지별 손익을 비교하려면 fork를 사용합니다. 같은 판과 시점의 기록이 있으면 기존 처리표부터 확인합니다.

### 자료 준비와 전달

**1. 연습 폴더에 계획과 목적 카드를 복사합니다.** 복제한 저장소의 최상위 폴더에서 시작합니다. 9단계까지 같은 터미널을 사용합니다. 1단계부터 다시 실행하면 연습 폴더와 원장을 새로 만들어 회차 ID가 겹치지 않습니다.

연습 명령은 임시 설정 폴더를 사용합니다. 마지막 단계에서 연습용 환경 변수 세 개를 해제합니다. 이미 이 변수를 사용 중이면 별도 터미널에서 연습합니다.

```sh
tool="$PWD/plugins/redteam-kit/scripts/main.py"
practice=$(mktemp -d)
export REDTEAM_KIT_DIRECTORY="$practice"
export REDTEAM_KIT_LEDGER="$practice/ledger.jsonl"
export REDTEAM_KIT_LANGUAGE=ko
cp examples/ko/plan.md examples/ko/goal.md "$practice/"
```

**2. 검토 지시서를 만듭니다.** 예제에서는 작성자와 실행자 모두 anthropic을 사용합니다. 도구가 `v1/BRIEF.md`를 만들고 검토자와 결과 경로를 표시합니다.

```sh
XDG_CONFIG_HOME="$practice/config" python3 "$tool" brief --stage plan --revision v1 --target plan.md --card goal.md --executor-vendor anthropic --out v1/BRIEF.md
```

입력, 출력과 인용 경로는 프로젝트 기준 상대 경로입니다. 대상과 근거가 여럿이면 `--target`과 `--evidence`를 반복합니다. 큰 파일은 `--section 경로:시작-끝`으로 줄 구간을 지정합니다.

목적 카드, 문답 원문(`--log`), 직전 지적(`--feedback`), 누적 원칙(`--principles`) 중 하나 이상이 필요합니다. 도구는 목적 카드와 같은 이름에 `.log.md`를 쓴 문답 원문을 자동으로 확인합니다. 예를 들어 `goal.md`의 문답은 `goal.log.md`입니다. 카드의 `cut_list`도 확인합니다. 별도 목록은 `--cut-list`로 지정합니다. result에는 `--shots 화면.png` 또는 `--no-shots "화면 변경 없음"`이 필요합니다.

**3. 검토 결과를 저장합니다.** 검토자에게 지시서와 공유할 수 있는 원문만 전달합니다. 자기 평가와 기대 결론은 제외합니다. 명령이 표시되면 인자와 공유 범위를 확인한 뒤 직접 실행합니다.

실제로는 다른 회사 모델의 답을 `v1/REDTEAM.md`에 저장합니다. 연습에서는 예시 답을 복사합니다.

```sh
cp examples/ko/REDTEAM.md "$practice/v1/REDTEAM.md"
```

### 확인과 기록

**4. 형식과 인용을 확인합니다.** 지시서 끝의 검사 명령은 프로젝트 안에 이 저장소 구조가 있을 때만 그대로 동작합니다. 연습처럼 도구가 다른 곳에 있으면 절대 경로 `"$tool"`을 사용합니다. 프로젝트 폴더와 언어는 지시서를 만들 때와 같아야 합니다.

```sh
XDG_CONFIG_HOME="$practice/config" python3 "$tool" check --verify-cites --brief v1/BRIEF.md v1/REDTEAM.md --directory "$practice" --language ko
```

종료 코드 1은 문서 위반, 2는 실행 오류입니다. 0이어도 근거와 대안이 타당한지 직접 읽습니다.

**5. 빈 처리표를 만듭니다.**

```sh
XDG_CONFIG_HOME="$practice/config" python3 "$tool" table --redteam v1/REDTEAM.md --out v1/PROCESSING.md
```

[처리표 작성 기준](docs/format.ko.md#처리표)에 따라 각 행에 처리와 사유를 적습니다. 높음 반론을 채택하거나 부분 채택하면 문서일치 또는 화면확인을 기록합니다. 연습에서는 네 행을 작성한 예시 파일로 빈 표를 교체합니다.

```sh
cp examples/ko/PROCESSING.md "$practice/v1/PROCESSING.md"
```

**6. 처리 결과를 원장에 기록합니다.** 검토자와 소요 시간은 예시 값입니다. 실제 검토에서는 검토자 이름과 소요 시간(분)을 입력합니다. 정답과 사후 지적을 미리 보지 않았을 때만 `--blind`를 사용합니다. 그 외에는 `--no-blind`를 씁니다. 원장마다 고유한 회차 ID가 필요합니다.

```sh
XDG_CONFIG_HOME="$practice/config" python3 "$tool" record --run export-v1-plan --stage plan --no-blind --latency-min 3 --table v1/PROCESSING.md --redteam v1/REDTEAM.md --target plan.md --reviewer openai
```

**7. 요청자가 결정할 항목을 확인합니다.** 요청자의 두 요구가 충돌하거나 요청한 기능을 포기하면 상정합니다. 목적 카드 변경과 높음 반론 기각도 상정합니다. 높음 기각 사유가 R1(근거 오독)이나 R2(이미 처리)이면 [상정 생략 조건](docs/format.ko.md#처리표)을 확인합니다. 예제에서는 빈 목록 `[]`이 표시됩니다.

```sh
XDG_CONFIG_HOME="$practice/config" python3 "$tool" escalations --run export-v1-plan
```

**8. 전달할 지시서를 확인합니다.** `request.md`의 맨 위 두 `---` 사이에 `redteam: done v1/PROCESSING.md`를 적습니다. 검토를 생략했다면 `redteam: skip 사유`를 씁니다. 연습에서는 머리말을 작성한 예시를 복사합니다. 기본 설정은 경고만 표시합니다. `--enforce`를 지정하면 누락이나 오류에 종료 코드 2를 반환합니다.

```sh
cp examples/ko/request.md "$practice/request.md"
XDG_CONFIG_HOME="$practice/config" python3 "$tool" gate request.md --enforce
```

**9. 사후 지적을 수동으로 집계합니다.** 연습에서는 요청자가 나중에 지적한 2건 중 1건을 미리 찾았다고 가정합니다. 요약의 `capture.rate`는 0.5입니다. 표로 측정하려면 [원인별 대조표](docs/format.ko.md#원인별-대조표)를 작성합니다. 수동 집계 인자 대신 `--table v1/MEASURE.md`를 지정합니다.

```sh
XDG_CONFIG_HOME="$practice/config" python3 "$tool" measure --run export-v1-plan --pointed 2 --caught 1
XDG_CONFIG_HOME="$practice/config" python3 "$tool" summary
unset REDTEAM_KIT_DIRECTORY REDTEAM_KIT_LEDGER REDTEAM_KIT_LANGUAGE
```

실제 프로젝트에서 다음 지시서를 만들 때는 `--feedback feedback.md --prev-run export-v1-plan`을 추가합니다. 측정할 수 없을 때만 `--no-measure "사유"`를 함께 지정합니다.

## 내 프로젝트에 적용하기

실제 프로젝트에서는 연습 명령 앞의 `XDG_CONFIG_HOME="$practice/config"`를 생략합니다. 아래 `setup` 명령은 사용자 설정 파일을 만듭니다. 기존 파일이 있으면 그대로 유지합니다. 복제한 저장소의 최상위 폴더에서 실행합니다. 다른 프로젝트를 검토하려면 `.`을 해당 폴더의 경로로 바꿉니다.

```sh
tool="$PWD/plugins/redteam-kit/scripts/main.py"
python3 "$tool" setup --directory .
python3 "$tool" config
```

사용자 설정은 XDG_CONFIG_HOME 아래 `redteam-kit/config.json`입니다. 기본 위치는 `~/.config/redteam-kit/config.json`입니다. [설정 예시](config.example.json)의 명령은 자리표시자입니다. 비밀값은 설정에 넣지 마십시오. config가 설정값을 그대로 출력합니다.

한국어로 전환하려면 설정 파일의 `language` 값을 `"ko"`로 고치거나 터미널에서 `export REDTEAM_KIT_LANGUAGE=ko`를 실행합니다. 한 회차만 바꾸려면 brief, check, table, record, measure, gate에 각각 `--language ko`를 지정합니다. setup에는 언어 인자가 없습니다.

| 키 | 뜻 | 기본값 | 환경 변수 |
|---|---|---|---|
| version | 설정 형식 판 | 1 | 없음 |
| directory | 프로젝트 루트 | 홈 기준 점 | REDTEAM_KIT_DIRECTORY |
| language | 지시서와 표의 언어 | en | REDTEAM_KIT_LANGUAGE |
| author_vendor | 작성자 회사 | anthropic | 없음 |
| reviewers | 후보별 이름과 회사. `command`는 출력만 하고 실행하지 않습니다. | openai, google 순. 이름과 vendor가 같고 command는 빈 문자열 | 없음 |
| ledger | 원장 파일 | 빈 문자열이면 기본 원장 | REDTEAM_KIT_LEDGER |
| max_brief_kb | 구간 미지정 글 자료 상한 | 40 (단위당 1,024바이트) | 없음 |

명령 인자, 환경 변수, 사용자 설정, 기본값 순으로 적용합니다. `--directory`, REDTEAM_KIT_DIRECTORY와 사용자 설정 파일이 모두 없으면 검토와 원장 명령은 현재 폴더를 사용합니다. config와 setup은 이때 홈 폴더를 사용합니다. config의 `ledger`는 빈 문자열도 유지하고 실제 경로는 `resolved_ledger`로 보여 줍니다. 원장 명령에서 `--ledger`로 파일을 바꿀 수 있습니다.

## 검토자 선정

설정 순서대로 작성자(`--author-vendor`)와 실행자(`--executor-vendor`)의 회사를 모두 제외하고 첫 후보를 선택합니다. 둘 다 anthropic이면 openai, 둘 중 하나가 openai이고 다른 하나가 anthropic이면 google입니다. 후보가 있으면 같은 회사 예외를 사용할 수 없습니다.

후보가 없을 때만 `--reviewer separate --same-vendor-reason "다른 후보 없음"`처럼 이름과 사유를 함께 지정합니다. 별도 세션을 사용하고 record에도 같은 두 인자를 전달합니다. command가 비어 있으면 수동 전달 방법을 표시합니다. 설정 예시의 `your-reviewer-cli --input {brief} --output {out}`에서 두 경로는 셸에 맞게 인용합니다.

## 검증 결과와 실패 사례

두 시험에서는 한국어 틀로만 모델을 평가했습니다. 검토자와 다른 회사의 모델이 채점했습니다. 사람은 채점에 참여하지 않았습니다.

시험 2에서 공개 판을 8회 실행해 검토 행 129개를 얻었습니다. 그중 유효한 행은 62개(48%), 불필요하거나 근거 없는 처방은 56개(43%)였습니다.

공개 판은 요청자가 나중에 지적한 7건 중 U4 한 건만 찾았습니다(1/7). 사후 요구 3건을 제외하면 4건 중 1건입니다(1/4).

[두 시험의 방법과 전체 결과](docs/evaluation.ko.md)를 확인할 수 있습니다. 이 도구는 인용 대조와 처리 이력 확인을 지원합니다. 요청자가 나중에 지적할 내용을 미리 찾는 능력은 확인되지 않았습니다.

| 비교 | 확인한 결과 | 결정 |
|---|---|---|
| 시험 1, 이전 판과 후보, 총 8회 | 오류 5종 모두 미검출에서 모두 검출로 개선. 지시서 생성 2/4에서 4/4. 요청자 지적 적중 2건에서 1건, 앞선 발견 적중 6건에서 5건 | 결정론 부분만 채택 |
| 시험 2, 공개 판과 지시문 수정안, 총 16회 | 129행에서 96행으로 감소. 정답 적중 동률, 반대 방향 권고 7건에서 16건. 인용 대조 위반은 두 판 모두 0건 | 수정안 폐기 |
| 공개 판이 놓친 내용 | 정답 15건 중 7건을 한 번도 찾지 못함. 그중 3건은 입력에 단서가 없는 사후 요구 | 요청자의 직접 확인 필요 |

주. 시험 1은 유효, 불필요, 근거 없는 처방, 반대 방향 권고 순으로 45+13+10+0=68행과 42+4+3+3=52행입니다. 시험 2는 유효, 불필요와 근거 없는 처방, 제약 위반, 반대 방향 권고 순으로 62+56+4+7=129행과 57+21+2+16=96행입니다. 제약 위반은 모두 경계 판정입니다. 각 행은 한 분류에만 속합니다.

- 표본은 4건이고 표본마다 모델 하나가 채점했습니다. 시험 1은 판마다 한 번씩 실행해 실행 편차를 구분할 수 없습니다.
- 시험 2에서는 양식으로 판을 구분할 수 있었습니다. 모델은 이전 세션에서 같은 표본을 접한 적이 있습니다.
- 허용 자료 밖 파일 열람 여부는 확인하지 않았습니다.
- 2026-12-20에 다른 회사의 모델 하나가 영어 지시서로 한 번 검토했습니다. 결과 문서의 형식과 인용 대조 위반은 0건이었습니다. 영어 틀의 적중률은 평가하지 않았습니다.

## 업데이트와 초기화

복제한 폴더에서 `git pull --ff-only`로 갱신합니다. 플러그인을 설치했다면 다음 두 명령으로 갱신합니다.

```sh
claude plugin marketplace update redteam-kit-catalog
claude plugin update redteam-kit@redteam-kit-catalog
```

기존 설정은 다시 저장하지 않고 새 키만 실행할 때 메모리에 보충합니다. 이전 판으로 돌아가려면 이전 배포본을 별도 폴더에서 사용합니다.

원장은 XDG_STATE_HOME 아래 `redteam-kit/ledger.jsonl`에 있습니다. 기본 위치는 `~/.local/state/redteam-kit/ledger.jsonl`입니다. 변경했다면 config의 resolved_ledger를 확인합니다. 초기화하려면 설정 파일과 원장을 백업한 뒤 삭제하고 환경 변수 지정도 해제합니다. 프로젝트에 만든 문서는 남습니다.

## 질문과 문제 해결

| 표시된 문구 | 해결 방법 |
|---|---|
| 구간 미지정 글 자료 ... 바이트가 ... 바이트를 초과합니다. | 원문은 그대로 둡니다. `--section plan.md:1-2`처럼 읽을 구간을 지정합니다. 구간을 지정한 대상과 근거, 캡처는 상한 합계에서 제외합니다. |
| 적격 검토자가 없습니다. | 다른 회사 후보를 추가하거나 후보가 없을 때만 이름과 사유를 지정합니다. |
| 줄 범위 밖 또는 인용문 불일치 | 지시서 입력 표의 원본 해시와 수정 시각을 확인하고 같은 판의 경로, 줄과 문구를 대조합니다. |
| 높음 반론 채택에는 문서일치 또는 화면확인이 필요합니다. | 문서나 화면을 확인하고 근거확인 칸을 채웁니다. |
| 상정에는 선택지와 레드팀 권고가 필요합니다. | 선택지별 손익과 권고 하나를 적습니다. |

## 포함하지 않는 기능

검토자 자동 실행과 훅은 없습니다. 도구는 네트워크를 사용하지 않습니다. 외부 검토자에게 어떤 자료를 보낼지는 작성자가 결정합니다.

[기여 방법](CONTRIBUTING.md) | [비공개 제보](SECURITY.md) | [MIT](LICENSE)