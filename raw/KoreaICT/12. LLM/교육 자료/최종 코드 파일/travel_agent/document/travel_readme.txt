전체 구조 요약

User
 ↓
Supervisor (라우팅)
 ↓
Planner (계획)
 ↓
Research (데이터 수집)
 ↓
Executor (보고서 생성)
 ↓
Communicator (전달)

추천 구조
travel_agent_project/
│
├─ main.py
├─ state.py
├─ models/
│   ├─ task.py
│   └─ __init__.py
│
├─ agents/
│   ├─ supervisor.py
│   ├─ planner.py
│   ├─ research.py
│   ├─ executor.py
│   ├─ communicator.py
│   └─ __init__.py
│
├─ graph/
│   ├─ workflow.py
│   └─ __init__.py
│
├─ tools/
│   ├─ travel_tools.py
│   └─ __init__.py
│
├─ utils/
│   ├─ file_utils.py
│   └─ __init__.py
│
└─ data/

위의 과정과 유사하게 Cafe를 위한 Multi-Agent 시스템을 구축하려고 합니다.
가이드 라인을 제시해 주세요.


파일 작성 순서
\models\task.py
\models\trip_plan.py
\models\research_result.py
\state.py
\tools\travel_tools.py
\tools\airport_api.py
\tools\constants.py
\tools\weather_api.py
\utils\file_utils.py
\agents\supervisor.py : 출장 준비를 제공해주는 AI 시스템의 Supervisor(관리자) 클래스입니다.
\agents\planner.py : 출장 계획 수립 (목적지, 기간 등 결정)
\agents\research.py : 항공권/호텔/날씨 정보 등을 조사하는 Agent입니다.
\agents\executor.py: 최종 보고서 생성
\agents\communicator.py: 최종 결과 사용자 전달
\graph\workflow.py
main.py


G:.
│  main.py
│  state.py
│  
├─agents
│  │  communicator.py
│  │  executor.py
│  │  planner.py
│  │  research.py
│  └─ supervisor.py
│          
│      
├─graph
│  └─ workflow.py
│          
│      
├─models
│  │  flight_info.py
│  │  hotel_info.py
│  │  research_result.py
│  │  task.py
│  │  weather_info.py
│  └─ trip_plan.py
│      
├─tools
│  │  airport_api.py
│  │  constants.py
│  │  hotel_api.py
│  └─ weather_api.py
│          
├─ui
│  │  flight_view.py
│  │  hotel_view.py
│  │  trip_plan_view.py
│  └─ weather_view.py
│          
├─utils
│  └─ file_utils.py