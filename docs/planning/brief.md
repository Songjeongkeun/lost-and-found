```json
{
  "overview": {
    "project_name": "사내 분실물 센터",
    "team_name": "오르빗팀",
    "team_members": [
      "김사과",
      "오렌지"
    ],
    "written_on": "2026-12-14",
    "summary": "사내에서 주운 물건을 웹에 등록하고 주인이 찾아가면 기록을 남겨서, 잃어버린 물건이 있는지 직원이 자리에서 바로 확인할 수 있게 한다."
  },
  "user_problem": {
    "target_users": "사내에서 물건을 잃어버리거나 주운 직원, 분실물을 보관하는 안내 데스크 담당자",
    "usage_context": "물건을 잃어버린 직원이 안내 데스크에 맡겨진 물건이 있는지 확인할 때, 주운 물건을 맡길 때",
    "current_method": "안내 데스크 서랍에 물건을 넣어 두고, 메신저 전체 공지로 주인을 찾는다.",
    "pain_points": "공지가 금방 묻혀서 주인이 모르고 지나가고, 누가 언제 찾아갔는지 기록이 없다.",
    "evidence": [
      "지난 분기 맡겨진 물건 40개 가운데 주인이 찾아간 물건 17개"
    ]
  },
  "goals": {
    "expected_change": "직원이 웹에서 맡겨진 물건을 직접 찾아보고, 찾아간 사람과 날짜가 기록으로 남는다.",
    "metrics": [
      {
        "name": "맡겨진 물건 가운데 주인이 찾아간 비율",
        "current_value": "43% (40개 중 17개)",
        "target_value": "80%",
        "measurement_method": "분기 말에 등록된 물건 수와 '주인 찾음' 상태인 물건 수를 비교한다.",
        "measurement_timing": "출시 3개월 뒤"
      }
    ]
  },
  "release_scope": {
    "features": [
      {
        "id": "FEAT-001",
        "name": "분실물 목록 보기",
        "behavior_and_value": "등록된 물건을 최근 등록 순으로 보여 주고, 물건 이름 검색과 분류 선택으로 좁혀 본다.",
        "priority": "높음",
        "included_in_release": true,
        "done_criteria": [
          "목록에 등록된 모든 물건이 물건 이름, 분류, 발견 장소, 등록일, 보관 상태와 함께 가장 최근에 등록한 물건부터 나타난다.",
          "검색어를 입력하면 물건 이름에 그 글자가 들어 있는 물건만 나타난다.",
          "분류를 고르면 그 분류의 물건만 나타나고, '전체'를 고르면 모든 물건이 다시 나타난다.",
          "검색이나 분류 선택 결과가 없으면 \"조건에 맞는 물건이 없습니다\"라고 나타난다."
        ]
      },
      {
        "id": "FEAT-002",
        "name": "분실물 등록",
        "behavior_and_value": "물건 이름, 분류, 발견 장소, 설명을 입력하면 물건을 목록에 추가한다.",
        "priority": "높음",
        "included_in_release": true,
        "done_criteria": [
          "물건 이름, 분류, 발견 장소를 입력해 등록하면 목록 맨 위에 '보관 중' 상태로 나타난다.",
          "등록한 물건의 보관 기한은 등록일에서 30일 뒤로 나타난다.",
          "물건 이름이나 발견 장소가 비어 있으면 등록되지 않는다.",
          "등록한 물건은 화면을 새로고침해도 목록에 남아 있다."
        ]
      },
      {
        "id": "FEAT-003",
        "name": "주인 찾음 처리",
        "behavior_and_value": "보관 중인 물건에 받아 가는 사람 이름을 입력하면 주인이 찾아간 것으로 기록한다.",
        "priority": "높음",
        "included_in_release": true,
        "done_criteria": [
          "보관 중인 물건에 받아 가는 사람 이름을 입력해 처리하면 상태가 '주인 찾음'으로 바뀌고 받아 간 사람 이름과 처리일이 나타난다.",
          "받아 가는 사람 이름이 비어 있으면 처리되지 않는다.",
          "이미 '주인 찾음'인 물건에는 주인 찾음 버튼이 나타나지 않고, 처리 요청을 보내도 처리되지 않는다.",
          "주인 찾음 처리한 물건은 화면을 새로고침해도 '주인 찾음' 상태와 받아 간 사람 이름이 그대로 나타난다."
        ]
      },
      {
        "id": "FEAT-004",
        "name": "주인 찾음 되돌리기",
        "behavior_and_value": "잘못 처리한 물건을 다시 '보관 중'으로 되돌린다.",
        "priority": "중간",
        "included_in_release": true,
        "done_criteria": [
          "'주인 찾음'인 물건을 되돌리면 상태가 '보관 중'으로 바뀌고, 받아 간 사람 이름과 처리일이 목록에서 사라진다.",
          "되돌린 물건은 다시 주인 찾음 처리를 할 수 있다.",
          "'보관 중'인 물건에는 되돌리기 버튼이 나타나지 않는다."
        ]
      }
    ],
    "out_of_scope": [
      "로그인",
      "사진 첨부",
      "물건 수정과 삭제",
      "보관 기한이 지난 물건의 자동 폐기",
      "메신저 알림"
    ],
    "supported_platforms": [
      "PC 웹 브라우저"
    ],
    "project_type": "웹 서비스",
    "tech_stack": [
      {
        "area": "백엔드",
        "choice": "Python, FastAPI",
        "reason": "팀이 익숙하고 빠르게 만들 수 있다.",
        "origin": "explicit"
      },
      {
        "area": "화면",
        "choice": "React",
        "reason": "검색, 분류 선택, 상태 변경을 새로고침 없이 바로 보여 줄 수 있다.",
        "origin": "explicit"
      },
      {
        "area": "데이터베이스",
        "choice": "SQLite",
        "reason": "별도 서버 없이 쓸 수 있다.",
        "origin": "explicit"
      }
    ],
    "service_components_and_integrations": "웹 화면, API 서버, 데이터베이스로 구성하고 외부 연동은 없다.",
    "access_install_and_run": "설치 없이 사내망에서 웹 주소로 접속한다."
  },
  "user_experience": {
    "flow": "물건을 잃어버린 직원은 분실물 목록에서 이름으로 검색하거나 분류를 골라 자기 물건이 있는지 확인한다. 안내 데스크 담당자는 주운 물건을 분실물 등록에서 추가한 뒤 분실물 목록으로 돌아온다. 주인이 물건을 받으러 오면 분실물 목록에서 받아 가는 사람 이름을 입력해 주인 찾음 처리를 한다. 잘못 처리했으면 되돌린다.",
    "screens": [
      {
        "id": null,
        "screen_or_step": "분실물 목록",
        "displayed_information": "물건 이름, 분류, 발견 장소, 설명, 등록일, 보관 기한, 보관 상태, 받아 간 사람 이름, 처리일, 보관 중인 물건 수",
        "input_fields": [
          "검색어",
          "분류(전체, 전자기기, 지갑·카드, 옷·가방, 기타)",
          "받아 가는 사람 이름"
        ],
        "user_action": "검색하기, 분류 고르기, 주인 찾음 버튼 누르기, 되돌리기 버튼 누르기, 물건 등록 버튼 누르기",
        "next_screen": "분실물 등록",
        "related_features": [
          "FEAT-001",
          "FEAT-003",
          "FEAT-004"
        ]
      },
      {
        "id": null,
        "screen_or_step": "분실물 등록",
        "displayed_information": "입력 오류 안내",
        "input_fields": [
          "물건 이름",
          "분류",
          "발견 장소",
          "설명"
        ],
        "user_action": "내용을 입력하고 등록 버튼 누르기, 취소 버튼 누르기",
        "next_screen": "분실물 목록",
        "related_features": [
          "FEAT-002"
        ]
      }
    ],
    "design_links": []
  },
  "policies": {
    "eligibility_and_permissions": "사내망에 접속한 직원은 누구나 물건을 등록하고, 주인 찾음 처리와 되돌리기를 할 수 있다.",
    "behavior_and_state_changes": "물건은 등록하면 '보관 중', 주인 찾음 처리를 하면 '주인 찾음', 되돌리면 다시 '보관 중' 상태가 된다. 보관 기한은 등록일에서 30일 뒤이며, 기한이 지나도 상태는 바뀌지 않는다.",
    "exceptions": [
      {
        "condition": "이미 주인 찾음인 물건을 다시 처리하려고 함",
        "system_response": "처리 기록을 저장하지 않는다.",
        "user_guidance": "\"이미 주인이 찾아간 물건입니다\"라고 보여 준다.",
        "recovery": "목록을 새로 불러와 지금 상태를 보여 준다.",
        "related_features": [
          "FEAT-003"
        ]
      },
      {
        "condition": "받아 가는 사람 이름을 입력하지 않음",
        "system_response": "처리 기록을 저장하지 않는다.",
        "user_guidance": "\"받아 가는 사람 이름을 입력해 주세요\"라고 보여 준다.",
        "recovery": "이름을 입력하고 다시 주인 찾음 버튼을 누르게 한다.",
        "related_features": [
          "FEAT-003"
        ]
      },
      {
        "condition": "물건 이름이나 발견 장소 없이 등록하려고 함",
        "system_response": "물건을 등록하지 않는다.",
        "user_guidance": "비어 있는 칸 아래에 \"물건 이름을 입력해 주세요\" 또는 \"발견 장소를 입력해 주세요\"라고 보여 준다.",
        "recovery": "이미 입력한 내용을 유지하고 비어 있는 칸만 입력하게 한다.",
        "related_features": [
          "FEAT-002"
        ]
      },
      {
        "condition": "보관 중인 물건을 되돌리려고 함",
        "system_response": "상태를 바꾸지 않는다.",
        "user_guidance": "\"보관 중인 물건은 되돌릴 수 없습니다\"라고 보여 준다.",
        "recovery": "목록을 새로 불러와 지금 상태를 보여 준다.",
        "related_features": [
          "FEAT-004"
        ]
      }
    ],
    "open_considerations": [
      "사진 첨부와 보관 기한이 지난 물건 처리 방법은 출시 후에 검토한다."
    ]
  },
  "data_rules": {
    "fields": [
      {
        "name": "물건 이름",
        "purpose": "목록 표시와 검색",
        "source": "사용자 입력",
        "format_and_structure": "50자 이하 글자",
        "required": true,
        "related_features": [
          "FEAT-001",
          "FEAT-002"
        ]
      },
      {
        "name": "분류",
        "purpose": "목록 표시와 분류별로 좁혀 보기",
        "source": "사용자 선택",
        "format_and_structure": "전자기기, 지갑·카드, 옷·가방, 기타 가운데 하나 (기본값: 기타)",
        "required": true,
        "related_features": [
          "FEAT-001",
          "FEAT-002"
        ]
      },
      {
        "name": "발견 장소",
        "purpose": "주인이 자기 물건인지 판단",
        "source": "사용자 입력",
        "format_and_structure": "50자 이하 글자",
        "required": true,
        "related_features": [
          "FEAT-001",
          "FEAT-002"
        ]
      },
      {
        "name": "설명",
        "purpose": "색깔, 상표 같은 특징 표시",
        "source": "사용자 입력",
        "format_and_structure": "200자 이하 글자",
        "required": false,
        "related_features": [
          "FEAT-001",
          "FEAT-002"
        ]
      },
      {
        "name": "등록일과 보관 기한",
        "purpose": "언제 맡겨졌고 언제까지 보관하는지 표시",
        "source": "시스템이 등록할 때 기록",
        "format_and_structure": "날짜 (보관 기한은 등록일에서 30일 뒤)",
        "required": true,
        "related_features": [
          "FEAT-001",
          "FEAT-002"
        ]
      },
      {
        "name": "보관 상태",
        "purpose": "주인이 찾아갔는지 구분",
        "source": "시스템이 주인 찾음 처리와 되돌리기에 따라 바꿈",
        "format_and_structure": "보관 중, 주인 찾음 가운데 하나",
        "required": true,
        "related_features": [
          "FEAT-001",
          "FEAT-003",
          "FEAT-004"
        ]
      },
      {
        "name": "받아 간 사람 이름과 처리일",
        "purpose": "누가 언제 찾아갔는지 기록",
        "source": "사용자 입력(이름), 시스템 기록(처리일)",
        "format_and_structure": "20자 이하 글자, 날짜",
        "required": null,
        "related_features": [
          "FEAT-003",
          "FEAT-004"
        ]
      }
    ],
    "storage_and_management": "물건과 처리 기록은 데이터베이스에 저장한다. 되돌리면 받아 간 사람 이름과 처리일을 비운다.",
    "input_validation": "물건 이름, 발견 장소, 받아 가는 사람 이름은 앞뒤 공백을 뺀 뒤 한 글자 이상이어야 한다. 글자 수 제한을 넘으면 저장하지 않는다. 검색은 영문 대소문자를 구분하지 않는다.\n받아 간 사람 이름과 처리일: '주인 찾음'일 때만 필수",
    "error_and_integrity_handling": "상태를 바꾸기 전에 지금 상태를 다시 확인해서, 두 사람이 동시에 처리해도 한 번만 처리된다. 저장에 실패하면 상태를 바꾸지 않고 다시 시도하게 한다."
  },
  "release_plan": {
    "milestones": [
      {
        "stage": "개발",
        "schedule": "2026-12-15 ~ 2026-12-17",
        "owner": "김하나",
        "deliverable": "사내 분실물 센터 웹 서비스",
        "completion_criteria": "네 기능의 완료 기준을 모두 통과한다."
      },
      {
        "stage": "출시",
        "schedule": "2026-12-18",
        "owner": "이두리",
        "deliverable": "사내 접속 주소",
        "completion_criteria": "직원이 주소로 접속해 물건을 등록하고, 검색하고, 주인 찾음 처리를 할 수 있다."
      }
    ],
    "pre_launch_checks": [
      "이미 주인이 찾아간 물건이 다시 처리되지 않는지, 되돌린 물건을 다시 처리할 수 있는지, 분류 선택과 검색을 함께 써도 결과가 맞는지 확인한다."
    ],
    "post_launch_checks": [
      "3개월 뒤 주인이 찾아간 비율이 80% 이상인지 확인한다."
    ],
    "glossary_and_references": [
      {
        "name": "보관 중",
        "definition": "안내 데스크에 맡겨졌고 아직 주인이 찾아가지 않은 상태",
        "url": null
      },
      {
        "name": "주인 찾음",
        "definition": "받아 간 사람 이름과 처리일이 기록된 상태",
        "url": null
      }
    ]
  }
}
```