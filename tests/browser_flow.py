"""Real Chrome browser regression against exact staged public mobile flow files."""
import functools
import http.server
import os
from pathlib import Path
import shutil
import threading
import unittest

from playwright.sync_api import sync_playwright, expect

ROOT=Path(os.environ.get("MOBILE_DEMO_ROOT") or Path(__file__).resolve().parents[1]).resolve()

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*_):
        pass

class MobileFlowBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        browser_path=os.environ.get("BROWSER_EXECUTABLE") or next(
            (p for name in ("google-chrome","chromium","chromium-browser")
             if (p:=shutil.which(name))),None)
        if not browser_path:
            raise RuntimeError("CHROME_REQUIRED_NO_SKIP")
        cls.engine=sync_playwright().start()
        cls.browser=cls.engine.chromium.launch(
            executable_path=browser_path,headless=True,
            args=["--no-sandbox","--disable-dev-shm-usage","--disable-background-networking"])
        cls.server=http.server.ThreadingHTTPServer(("127.0.0.1",0),
            functools.partial(QuietHandler,directory=str(ROOT)))
        cls.worker=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.worker.start()
        cls.origin=f"http://127.0.0.1:{cls.server.server_port}"
        print("Observed Chrome:",cls.browser.version,flush=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.engine.stop()
        cls.server.shutdown()
        cls.server.server_close()
        cls.worker.join(timeout=5)

    def setUp(self):
        self.context=self.browser.new_context(viewport={"width":375,"height":812})
        self.addCleanup(self.context.close)
        self.external=[]
        self.script_errors=[]
        def local_only(route):
            if route.request.url.startswith(self.origin+"/"):
                route.continue_()
            else:
                self.external.append(route.request.url)
                route.abort()
        self.context.route("**/*",local_only)
        self.page=self.context.new_page()
        self.page.on("pageerror",lambda err:self.script_errors.append(str(err)))
        self.page.goto(self.origin)
        expect(self.page.locator("#progress")).to_have_text("Step 1 of 3")

    def tearDown(self):
        self.assertEqual(self.external,[],"No third-party or network activity")
        self.assertEqual(self.script_errors,[],"No browser script errors")

    def test_guarded_journey_focus_back_and_reset(self):
        self.page.locator("#next").click()
        expect(self.page.locator("#error")).to_contain_text("Select a template")
        expect(self.page.locator('input[name="template"]').first).to_be_focused()
        expect(self.page.locator("#progress")).to_have_text("Step 1 of 3")
        self.page.locator('input[value="booking"]').check()
        self.page.locator("#next").click()
        expect(self.page.locator("#progress")).to_have_text("Step 2 of 3")
        expect(self.page.locator('[data-panel="1"] h2')).to_be_focused()
        self.page.locator("#journey-label").fill("x")
        self.page.locator("#next").click()
        expect(self.page.locator("#error")).to_contain_text("between 3 and 50")
        expect(self.page.locator("#journey-label")).to_be_focused()
        self.page.locator("#journey-label").fill("Fictional support booking")
        self.page.locator("#next").click()
        expect(self.page.locator("#progress")).to_have_text("Step 3 of 3")
        expect(self.page.locator("#selected-template")).to_have_text("Booking flow")
        expect(self.page.locator("#selected-label")).to_have_text("Fictional support booking")
        self.page.locator("#back").click()
        expect(self.page.locator("#journey-label")).to_have_value("Fictional support booking")
        self.page.locator("#next").click()
        self.page.locator("#next").click()
        expect(self.page.locator("#progress")).to_have_text("Journey complete")
        expect(self.page.locator("#next")).to_be_hidden()
        self.page.locator("#restart").click()
        expect(self.page.locator("#progress")).to_have_text("Step 1 of 3")
        expect(self.page.locator('input[value="booking"]')).not_to_be_checked()

    def test_reduced_motion_forced_colors_validation_and_reset(self):
        self.page.set_viewport_size({"width":320,"height":812})
        self.page.emulate_media(reduced_motion="reduce",forced_colors="active")
        self.page.reload()
        media=self.page.evaluate("""() => ({
          reduced:matchMedia('(prefers-reduced-motion: reduce)').matches,
          forced:matchMedia('(forced-colors: active)').matches,
          viewport:innerWidth
        })""")
        self.assertEqual(media,{"reduced":True,"forced":True,"viewport":320})
        primary=self.page.locator("#next")
        expect(primary).to_be_visible()
        expect(primary).to_be_enabled()
        forced=primary.evaluate("""el => {
          const css=getComputedStyle(el);
          return {background:css.backgroundColor,foreground:css.color,
            border:parseFloat(css.borderTopWidth)>0 && css.borderTopStyle!=='none',
            duration:css.transitionDuration};
        }""")
        self.assertNotEqual(forced["background"],forced["foreground"])
        self.assertTrue(forced["border"])
        self.assertTrue(all(float(s.strip().removesuffix("s"))==0
                            for s in forced["duration"].split(",")))
        # Actual Enter makes focus visibility part of keyboard recovery.
        primary.press("Enter")
        radio=self.page.get_by_role("radio",name="Sign-up flow",exact=True)
        expect(radio).to_be_focused()
        expect(radio).to_have_attribute("aria-invalid","true")
        expect(radio).to_have_attribute("aria-describedby","error")
        expect(self.page.locator("#error")).to_contain_text("Select a template")
        self.assertTrue(radio.evaluate("""el => {
          const css=getComputedStyle(el);
          return css.outlineStyle!=='none' && parseFloat(css.outlineWidth)>0;
        }"""))
        self.page.get_by_role("radio",name="Booking flow",exact=True).check()
        primary.press("Enter")
        expect(self.page.locator('[data-panel="1"] h2')).to_be_focused()
        label=self.page.get_by_label("Journey label",exact=True)
        label.fill("x")
        primary.press("Enter")
        expect(label).to_be_focused()
        expect(label).to_have_attribute("aria-invalid","true")
        expect(label).to_have_attribute("aria-describedby","label-hint error")
        expect(self.page.locator("#error")).to_contain_text("between 3 and 50")
        label.fill("Fictional media preference booking")
        primary.press("Enter")
        expect(self.page.locator("#selected-label")).to_have_text(
            "Fictional media preference booking")
        expect(self.page.locator("#progress")).to_have_text("Step 3 of 3")
        self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth"),320)
        primary.press("Enter")
        expect(self.page.locator('[data-panel="3"] h2')).to_be_focused()
        expect(self.page.locator("#restart")).to_be_visible()
        self.page.locator("#restart").press("Enter")
        expect(self.page.locator("#progress")).to_have_text("Step 1 of 3")
        expect(self.page.locator('[data-panel="0"] h2')).to_be_focused()
        expect(self.page.locator("#error")).to_be_empty()
        self.assertEqual(self.page.locator('input[name="template"]:checked').count(),0)
        expect(label).to_have_value("")
        self.assertEqual(self.page.locator('[aria-invalid="true"]').count(),0)
        # Negative control: preference reset must actually remove emulation.
        self.page.emulate_media(reduced_motion="no-preference",forced_colors="none")
        normal=primary.evaluate("""el => ({
          forced:matchMedia('(forced-colors: active)').matches,
          reduced:matchMedia('(prefers-reduced-motion: reduce)').matches,
          background:getComputedStyle(el).backgroundColor,
          duration:getComputedStyle(el).transitionDuration
        })""")
        self.assertFalse(normal["forced"])
        self.assertFalse(normal["reduced"])
        self.assertNotEqual(normal["background"],forced["background"])
        self.assertTrue(any(float(s.strip().removesuffix("s"))>0
                            for s in normal["duration"].split(",")))

    def test_320px_to_desktop_layout_and_no_hidden_panels_in_tab_order(self):
        for width,height in ((320,700),(375,812),(768,1024),(1440,900)):
            with self.subTest(width=width):
                self.page.set_viewport_size({"width":width,"height":height})
                metrics=self.page.evaluate("""() => ({
                  page:document.documentElement.scrollWidth,
                  viewport:innerWidth,
                  selected:document.querySelectorAll('[data-panel]:not([hidden])').length,
                  main:document.querySelectorAll('main').length,
                  controls:[...document.querySelectorAll('.actions button:not([hidden])')].every(x=>x.getBoundingClientRect().height>=44)
                })""")
                self.assertLessEqual(metrics["page"],metrics["viewport"])
                self.assertEqual(metrics["selected"],1)
                self.assertEqual(metrics["main"],1)
                self.assertTrue(metrics["controls"])


    def test_hosted_recovery_scenario_and_bounded_retry(self):
        self.page.goto(self.origin+"/recovery.html")
        expect(self.page.locator("#phase")).to_have_text("Ready")
        trace=self.page.locator("#trace li")
        self.assertEqual(trace.count(),0)
        expect(self.page.locator("#trace-empty")).to_be_visible()
        # Deliberately invoke a hidden control to probe the model rejection path.
        self.page.locator("#fail").evaluate("el=>el.click()")
        expect(self.page.locator("#status")).to_contain_text("Action rejected:")
        expect(self.page.locator("#phase")).to_have_text("Ready")
        self.assertEqual(trace.count(),0)
        self.page.locator("#start").click()
        expect(self.page.locator("#phase")).to_have_text("Operation pending")
        self.page.locator("#fail").click()
        expect(self.page.locator("#phase")).to_have_text("Recovery needed")
        for attempt in (2,3):
            self.page.locator("#retry").click()
            expect(self.page.locator("#attempts")).to_contain_text("Attempt "+str(attempt)+" of 3")
            self.page.locator("#fail").click()
        expect(self.page.locator("#retry")).to_be_hidden()
        expect(self.page.locator("#status")).to_contain_text("budget reached")
        self.assertEqual(trace.all_text_contents(),[
            "START: ready → running · attempt 1",
            "FAIL: running → blocked · attempt 1",
            "RETRY: blocked → running · attempt 2",
            "FAIL: running → blocked · attempt 2",
            "RETRY: blocked → running · attempt 3",
            "FAIL: running → blocked · attempt 3"])
        self.page.locator("#retry").evaluate("el=>el.click()")
        expect(self.page.locator("#status")).to_contain_text("RETRY_BUDGET_EXHAUSTED")
        self.assertEqual(trace.count(),6)
        self.page.locator("#reset").click()
        self.assertEqual(trace.count(),0)
        expect(self.page.locator("#trace-empty")).to_be_visible()
        self.page.locator("#scenario").select_option("validation")
        self.page.locator("#start").click()
        self.page.locator("#fail").click()
        expect(self.page.locator("#retry")).to_be_hidden()
        expect(self.page.locator("#fix")).to_be_visible()
        self.page.locator("#fix").click()
        self.page.locator("#success").click()
        expect(self.page.locator("#phase")).to_have_text("Recovered")
        self.assertEqual(trace.all_text_contents(),[
            "START: ready → running · attempt 1",
            "FAIL: running → blocked · attempt 1",
            "FIX: blocked → running · attempt 2",
            "SUCCEED: running → done · attempt 2"])
        self.page.set_viewport_size({"width":320,"height":700})
        self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth"),320)
        self.assertIn("connect-src 'none'",self.page.locator('meta[http-equiv="Content-Security-Policy"]').get_attribute("content"))
        self.page.locator("#scenario").select_option("conflict")
        self.assertEqual(trace.count(),0)
        expect(self.page.locator("#phase")).to_have_text("Ready")
        expect(self.page.locator("#trace-empty")).to_be_visible()


    def test_offline_notification_lab_dismiss_snooze_restore(self):
        self.page.goto(self.origin+"/notifications.html")
        expect(self.page.locator("#status")).to_contain_text("3 visible")
        self.assertEqual(self.page.locator("#notices li").count(),3)
        self.page.get_by_role("button",name="Snooze visually · sample-warning").click()
        expect(self.page.locator("#status")).to_contain_text("1 snoozed")
        expect(self.page.locator("#status")).to_be_focused()
        self.page.get_by_role("button",name="Dismiss · sample-alert").click()
        expect(self.page.locator("#status")).to_contain_text("1 dismissed")
        self.page.get_by_role("button",name="Restore · sample-alert").click()
        expect(self.page.locator("#status")).to_contain_text("2 visible")
        self.page.locator("#reset").click()
        expect(self.page.locator("#status")).to_contain_text("3 visible")
        self.page.set_viewport_size({"width":320,"height":720})
        self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth"),320)
        self.assertIn("connect-src 'none'",self.page.locator('meta[http-equiv="Content-Security-Policy"]').get_attribute("content"))

    def test_notification_action_limit_keyboard_reset_and_resume(self):
        self.page.goto(self.origin+"/notifications.html")
        self.page.set_viewport_size({"width":320,"height":720})
        for n in range(99):
            label=("Restore" if n%2 else "Snooze visually")+" · sample-info"
            self.page.get_by_role("button",name=label,exact=True).click()
        status=self.page.locator("#status")
        expect(status).to_contain_text("2 visible · 1 snoozed · 0 dismissed")
        expect(status).not_to_contain_text("limit reached")
        last=self.page.get_by_role("button",name="Restore · sample-info",exact=True)
        expect(last).to_be_enabled()
        last.press("Enter")
        expect(status).to_contain_text("3 visible · 0 snoozed · 0 dismissed")
        expect(status).to_contain_text("100-action limit reached")
        expect(status).to_contain_text("Choose Reset fictional inbox")
        expect(status).to_be_focused()
        self.assertEqual(self.page.locator("#notices button:disabled").count(),9)
        reset=self.page.get_by_role("button",name="Reset fictional inbox",exact=True)
        expect(reset).to_be_enabled()
        self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth"),320)
        # All notice actions leave the native Tab order; Reset is the next control.
        status.press("Tab")
        expect(reset).to_be_focused()
        reset.press("Enter")
        expect(reset).to_be_focused()
        expect(status).to_contain_text("3 visible · 0 snoozed · 0 dismissed")
        expect(status).not_to_contain_text("limit reached")
        self.page.get_by_role("button",name="Dismiss · sample-alert",exact=True).press("Enter")
        expect(status).to_contain_text("2 visible · 0 snoozed · 1 dismissed")
        expect(status).to_be_focused()

if __name__=="__main__":
    unittest.main(verbosity=2)
