# 프로젝트: {프로젝트명}

## 🚨 절대 준수 규칙 (CRITICAL RULES)
1. **AGENTS.md 필수 로드**: 모든 에이전트는 작업을 시작할 때 항상 가장 먼저 이 [AGENTS.md](file:///Users/jeongseungpil/Ssspil/projects/side/antigravity_harness_framework/AGENTS.md) 파일을 필수로 읽고 규칙을 이해해야 합니다.
2. **코드 작성 전 3단계 프로세스 (탐색 ➡️ 계획 ➡️ 실행)**:
   * **탐색**: 코드를 수정하기 전, 먼저 에이전트에게 특정 문제가 어떻게 처리되고 있는지 대상 코드베이스를 분석하고 설명하게 합니다.
   * **계획**: 수정할 파일, 필요한 의존성, 로직 등이 포함된 구체적인 '구현 계획'을 수립한 후, **반드시 사용자에게 명시적으로 물어보고 검토 및 승인을 받아야 합니다.**
   * **실행**: 사용자가 계획을 승인한 경우에만 비로소 실제 코드 수정을 지시 및 집행합니다.

---

## 🛠️ 기술 스택
- {프레임워크 (예: Next.js 15)}
- {언어 (예: TypeScript strict mode)}
- {스타일링 (예: Vanilla CSS or Tailwind CSS)}

## 📐 아키텍처 규칙
- CRITICAL: {절대 지켜야 할 규칙 1 (예: 모든 API 로직은 app/api/ 라우트 핸들러에서만 처리)}
- CRITICAL: {절대 지켜야 할 규칙 2 (예: 클라이언트 컴포넌트에서 직접 외부 API를 호출하지 말 것)}
- {일반 규칙 (예: 컴포넌트는 components/ 폴더에, 타입은 types/ 폴더에 분리)}

## 🔄 개발 프로세스
- CRITICAL: 새 기능 구현 시 반드시 테스트를 먼저 작성하고, 테스트가 통과하는 구현을 작성할 것 (TDD)
- 커밋 메시지는 conventional commits 형식을 따를 것 (feat:, fix:, docs:, refactor:)

## ⌨️ 명령어
- `npm run dev`      # 개발 서버 실행
- `npm run build`    # 프로덕션 빌드
- `npm run lint`     # ESLint 정적 분석
- `npm run test`     # 테스트 구동
