"""session_start_context.py 시험. 지식 베이스와 저장소 폴더는 임시 폴더에 지어낸 것이다.
돌리기: python3 -m unittest discover -s <이 폴더>
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
HOOKS = os.path.dirname(HERE)
SCRIPT = os.path.join(HOOKS, "session_start_context.py")


class SessionStartContextTest(unittest.TestCase):

    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="session-start-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.kb = os.path.join(self.tmp, "kb")
        self.app = os.path.join(self.tmp, "dev", "app")
        self.inner = os.path.join(self.app, "packages", "inner")
        self.other = os.path.join(self.tmp, "dev", "app-other")
        for folder in (os.path.join(self.kb, "wiki", "projects"), os.path.join(self.app, "src"), self.inner, self.other):
            os.makedirs(folder)
        self.write("wiki/projects/app.md", (
            "# app\n\n- 뭐 하는 프로젝트: 지어낸 앱\n- 저장소: `%s` (GitHub `fake/app`). 문서는 그 저장소의 `docs/`\n\n"
            "## 유효한 결정\n- 아래 탭으로 이동한다 (D-20260105-02)\n" % self.app))
        self.write("wiki/projects/inner.md", "# inner\n\n- 위치: `%s`\n\n## 유효한 결정\n- 없음\n" % self.inner)
        self.write("wiki/projects/nowhere.md", "# nowhere\n\n- 저장소: 위치 미확인. 루트에 `docker-compose.yml`\n")
        self.write("wiki/board.md", (
            "# 상황판\n\n설명 글.\n\n"
            "## other\n- 어디까지: 다른 프로젝트의 일\n- 고친 날짜: 2026-01-01\n\n"
            "## app\n- 어디까지: 로그인 화면까지\n- 다음 할 일: 결제 화면\n- 막힌 것: 없음\n- 고친 날짜: 2026-01-05\n\n"
            "## inner\n- 어디까지: 안쪽 꾸러미\n- 고친 날짜: 2026-01-06\n"))

    def write(self, rel, text):
        with open(os.path.join(self.kb, rel), "w", encoding="utf-8") as handle:
            handle.write(text)

    def hook(self, cwd, source="startup", kb="default", raw=None):
        env = dict(os.environ)
        env.pop("KNOWLEDGE_BASE_DIR", None)
        env.pop("CLAUDE_PROJECT_DIR", None)
        if kb is not None:
            env["KNOWLEDGE_BASE_DIR"] = self.kb if kb == "default" else kb
        payload = raw if raw is not None else json.dumps({
            "session_id": "abc123", "transcript_path": "/fake/transcript.jsonl", "cwd": cwd,
            "hook_event_name": "SessionStart", "source": source, "model": "claude-fake-1"})
        done = subprocess.run([sys.executable, SCRIPT], input=payload.encode("utf-8"),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
        return done.returncode, done.stdout.decode("utf-8"), done.stderr.decode("utf-8")

    def test_prints_card_and_only_that_board_block(self):
        code, out, err = self.hook(self.app)
        self.assertEqual((code, err), (0, ""))
        self.assertIn("프로젝트 `app`", out)
        self.assertIn("[프로젝트 카드: wiki/projects/app.md]\n# app\n", out)
        self.assertIn("- 아래 탭으로 이동한다 (D-20260105-02)", out)
        self.assertIn("[상황판: wiki/board.md 의 app 묶음]\n## app\n- 어디까지: 로그인 화면까지\n", out)
        self.assertTrue(out.rstrip().endswith("- 고친 날짜: 2026-01-05"))
        for word in ("다른 프로젝트의 일", "안쪽 꾸러미", "설명 글", "# inner", "# nowhere"):
            self.assertNotIn(word, out)
        self.assertFalse(out.lstrip().startswith("{"))   # 글자 출력으로 읽혀야 한다

    def test_folder_below_the_repository_matches(self):
        self.assertIn("프로젝트 `app`", self.hook(os.path.join(self.app, "src"))[1])

    def test_longest_matching_repository_wins(self):
        out = self.hook(self.inner)[1]
        self.assertIn("프로젝트 `inner`", out)
        self.assertIn("## inner\n- 어디까지: 안쪽 꾸러미", out)
        self.assertNotIn("로그인 화면까지", out)

    def test_nothing_when_no_project_matches(self):
        for folder in (self.other, self.tmp, os.path.dirname(self.app), "/"):
            self.assertEqual(self.hook(folder), (0, "", ""), folder)

    def test_nothing_on_resume_and_fork_but_printed_on_clear_and_compact(self):
        for source in ("resume", "fork"):
            self.assertEqual(self.hook(self.app, source), (0, "", ""))
        for source in ("startup", "clear", "compact"):
            self.assertIn("프로젝트 `app`", self.hook(self.app, source)[1])

    def test_nothing_without_knowledge_base(self):
        self.assertEqual(self.hook(self.app, kb=None), (0, "", ""))
        self.assertEqual(self.hook(self.app, kb=os.path.join(self.tmp, "없는-폴더")), (0, "", ""))
        self.assertEqual(self.hook(self.app, kb=self.app), (0, "", ""))

    def test_bad_input_is_silent(self):
        for raw in ("", "깨진 입력", "[]", '{"source": "startup"}', '{"cwd": 3}'):
            self.assertEqual(self.hook(self.app, raw=raw), (0, "", ""), raw)

    def test_card_without_board_block(self):
        self.write("wiki/board.md", "# 상황판\n\n## other\n- 어디까지: 다른 일\n")
        out = self.hook(self.app)[1]
        self.assertIn("[프로젝트 카드: wiki/projects/app.md]", out)
        self.assertNotIn("상황판:", out)
        self.assertNotIn("다른 일", out)

    def test_git_worktree_of_the_repository_matches(self):
        tree = os.path.join(self.tmp, "trees", "feature")
        os.makedirs(os.path.join(tree, "src"))
        with open(os.path.join(tree, ".git"), "w", encoding="utf-8") as handle:
            handle.write("gitdir: %s/.git/worktrees/feature\n" % self.app)
        self.assertIn("프로젝트 `app`", self.hook(os.path.join(tree, "src"))[1])

    def test_long_output_is_cut_below_the_hook_limit(self):
        self.write("wiki/board.md", "# 상황판\n\n## app\n- 어디까지: " + "가" * 20000 + "\n- 고친 날짜: 2026-01-05\n")
        self.write("wiki/projects/app.md", "# app\n\n- 저장소: `%s`\n\n## 유효한 결정\n" % self.app + "- 결정 줄\n" * 3000)
        out = self.hook(self.app)[1]
        self.assertLess(len(out), 10000)
        self.assertIn("이 줄의 뒤는 wiki/board.md 에서 읽는다", out)
        self.assertIn("- 고친 날짜: 2026-01-05", out)   # 긴 줄 뒤의 줄이 밀려나지 않는다
        self.assertIn("뒤는 wiki/projects/app.md 에서 읽는다", out)

    def test_long_taste_card_and_board_together_stay_below_the_hook_limit(self):
        self.write("wiki/context.md", "# 맥락\n\n## taste (취향)\n" + "- 취향 줄\n" * 3000 + "\n## tools\n- 도구 줄\n")
        self.write("wiki/board.md", "# 상황판\n\n## app\n" + ("- 어디까지: " + "가" * 500 + "\n") * 40)
        self.write("wiki/projects/app.md", "# app\n\n- 저장소: `%s`\n\n## 유효한 결정\n" % self.app + "- 결정 줄\n" * 3000)
        out = self.hook(self.app)[1]
        self.assertLess(len(out), 10000)
        self.assertIn("뒤는 wiki/context.md 에서 읽는다", out)
        self.assertIn("[프로젝트 카드: wiki/projects/app.md]", out)   # 긴 취향 절이 카드와 상황판을 밀어내지 않는다
        self.assertIn("[상황판: wiki/board.md 의 app 묶음]", out)
        self.assertNotIn("도구 줄", out)

    def write_context(self):
        self.write("wiki/context.md", (
            "# 나에 대한 맥락\n\n설명 글.\n\n"
            "## work (일·목표)\n- 회사 일 줄\n\n"
            "## taste (소통 방식·선호·성향)\n- 결론을 먼저 듣고 싶어 한다 (X-20260103-01)\n- 버튼은 각진 모양을 좋아한다 (2026-01-04 10:20)\n\n"
            "## tools (기기)\n- 맥북 줄\n"))

    def test_taste_section_goes_into_a_session_outside_any_project(self):
        self.write_context()
        for folder in (self.other, self.tmp, "/"):
            code, out, err = self.hook(folder)
            self.assertEqual((code, err), (0, ""), folder)
            self.assertIn("[사용자의 취향: wiki/context.md 의 taste 절]\n## taste (소통 방식·선호·성향)\n- 결론을 먼저 듣고 싶어 한다", out)
            self.assertTrue(out.rstrip().endswith("- 버튼은 각진 모양을 좋아한다 (2026-01-04 10:20)"))
            for word in ("회사 일 줄", "맥북 줄", "설명 글", "프로젝트 카드", "상황판", "저장소다"):
                self.assertNotIn(word, out)
            self.assertFalse(out.lstrip().startswith("{"))

    def test_taste_section_comes_with_the_card_in_a_project_folder(self):
        self.write_context()
        out = self.hook(self.app)[1]
        self.assertIn("- 버튼은 각진 모양을 좋아한다", out)
        self.assertIn("[프로젝트 카드: wiki/projects/app.md]\n# app\n", out)
        self.assertIn("[상황판: wiki/board.md 의 app 묶음]\n## app\n", out)
        self.assertLess(out.index("사용자의 취향"), out.index("프로젝트 카드"))
        for word in ("회사 일 줄", "맥북 줄"):
            self.assertNotIn(word, out)

    def test_no_taste_section_is_silent(self):
        self.write("wiki/context.md", "# 나에 대한 맥락\n\n## work (일·목표)\n- 회사 일 줄\n\n## tasteless\n- 다른 절\n")
        self.assertEqual(self.hook(self.other), (0, "", ""))
        out = self.hook(self.app)[1]
        self.assertIn("[프로젝트 카드: wiki/projects/app.md]", out)
        for word in ("취향", "회사 일 줄", "다른 절"):
            self.assertNotIn(word, out)

    def test_taste_without_project_cards_folder(self):
        self.write_context()
        shutil.rmtree(os.path.join(self.kb, "wiki", "projects"))
        self.assertIn("- 버튼은 각진 모양을 좋아한다", self.hook(self.app)[1])

    def test_taste_is_not_repeated_on_resume_and_fork(self):
        self.write_context()
        for source in ("resume", "fork"):
            self.assertEqual(self.hook(self.other, source), (0, "", ""))
        for source in ("startup", "clear", "compact"):
            self.assertIn("- 버튼은 각진 모양을 좋아한다", self.hook(self.other, source)[1])

    def test_hook_is_registered_for_session_start(self):
        with open(os.path.join(HOOKS, "hooks.json"), encoding="utf-8") as handle:
            config = json.load(handle)
        commands = [hook["command"] for group in config["hooks"]["SessionStart"] for hook in group["hooks"]
                    if hook["type"] == "command"]
        self.assertEqual(len(commands), 1)
        self.assertIn("session_start_context.py", commands[0])
        self.assertIn("${CLAUDE_PLUGIN_ROOT}", commands[0])
        self.assertEqual(sorted(config["hooks"]), ["SessionStart", "UserPromptSubmit"])

    def test_plain_words_reminder_prints_the_text(self):
        # 2026-12-19 주 1회 정리가 시작한 실험: 입력마다 못 알아들을 곳을 보라는 글을 붙인다
        with open(os.path.join(HOOKS, "hooks.json"), encoding="utf-8") as handle:
            config = json.load(handle)
        [command] = [hook["command"] for group in config["hooks"]["UserPromptSubmit"] for hook in group["hooks"]]
        result = subprocess.run(["sh", "-c", command], env={**os.environ, "CLAUDE_PLUGIN_ROOT": os.path.dirname(HOOKS)},
                                input="{}", capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        self.assertIn("설명 순서", result.stdout)


if __name__ == "__main__":
    unittest.main()
