# graphrag-ontology-test

[graphrag-ontology-ko](../graphrag-ontology-ko) 템플릿을 한국 법령 데이터로 시험 실행하는 폴더.

- 데이터: 법령 63개(8,250조), KoBLEX 다중 홉 질문 194개 + 직접 작성할 답변 불가 질문
- 계획: [report/PLAN.md](report/PLAN.md) · 확정 사항: `docs/WORKFLOW.md` Project facts, `report/PROCESS.md` §0
- 조사 기록: `notes/`
- 마감 2026-12-30, 예산 $35($30에서 중단)

시스템 코드는 템플릿에서 가져온다. 버그는 템플릿에서 고친 뒤 여기로 복사한다.
- 가져온 것: 템플릿 커밋 `c245969`(2026-12-15)의 `src/graphrag_ko/`(`demo.py` 제외: 템플릿의 `tests/`를 읽는다), `third_party/autorag/`(라이선스), `prompts/`(시작 버전), `configs/examples/`, `labkit.yaml`, `requirements.txt`, `docs/ONTOLOGY.md`와 각 폴더 README. 테스트는 템플릿에만 있다. 2026-12-15에 `src/graphrag_ko/graph_retrieve.py`를 다시 복사했다(`expansion.seed_rest` 추가, 코퍼스에 없는 노드를 확장에서 제외). `graph_rules.py`와 `graph_extract.py`도 다시 복사했다(프롬프트에 온톨로지와 조문 이름 전달). 템플릿에는 아직 커밋되지 않음.
KoBLEX(CC BY-NC 4.0) 원본은 `scratch/`(git 무시)에만 두고 커밋하지 않는다.
