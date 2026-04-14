import undetected_chromedriver as uc
from plyer import notification
import time


def start_monitor(target_handle):
    options = uc.ChromeOptions()
    # options.add_argument('--headless') # Headless often triggers more bot checks

    driver = uc.Chrome(options=options)
    driver.get(f"https://x.com/{target_handle}")

    print(f"Monitoring {target_handle}... Keep this window open.")

    # JavaScript to inject
    # This script watches the timeline div for new 'article' tags (tweets)
    injection_script = """
    const targetNode = document.querySelector('main');
    const config = { childList: true, subtree: true };

    const callback = function(mutationsList, observer) {
        for(const mutation of mutationsList) {
            if (mutation.type === 'childList') {
                const newTweets = document.querySelectorAll('article[data-testid="tweet"]');
                if (newTweets.length > 0) {
                    // We send a signal back to the title so Python can read it
                    document.title = "NEW_TWEET_DETECTED";
                }
            }
        }
    };

    const observer = new MutationObserver(callback);
    observer.observe(targetNode, config);
    """

    driver.execute_script(injection_script)

    try:
        while True:
            # Python monitors the page title for the signal from our JS injection
            if driver.title == "NEW_TWEET_DETECTED":
                notification.notify(
                    title="X Monitor",
                    message=f"New activity detected on @{target_handle}'s profile!",
                    timeout=5
                )
                # Reset title and wait a bit
                driver.execute_script(f"document.title = '{target_handle} / X'")

            time.sleep(5)
    except KeyboardInterrupt:
        driver.quit()


if __name__ == "__main__":
    # Replace with the handle you want to watch
    start_monitor("Sumitgdrq")