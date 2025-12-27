"""
Command-line interface for Browser Forensics Automation Tool.
"""

import argparse
import logging
import sys
from pathlib import Path
from typing import List, Optional

from .collectors.chrome import ChromeCollector
from .collectors.edge import EdgeCollector
from .collectors.firefox import FirefoxCollector
from .utils.paths import get_browser_profiles
from .utils.schema import BrowserArtifacts
from .reporter.json_reporter import export_json
from .reporter.html_reporter import export_html

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def collect_browser_artifacts(browser: str, decrypt_enabled: bool = False) -> List[BrowserArtifacts]:
    """
    Collect artifacts from all profiles of a browser.
    
    Args:
        browser: Browser name ('chrome', 'edge', 'firefox')
        decrypt_enabled: Whether to attempt password decryption
        
    Returns:
        List of BrowserArtifacts objects
    """
    profiles = get_browser_profiles(browser)
    
    if not profiles:
        logger.warning(f"No {browser} profiles found")
        return []
    
    artifacts = []
    
    # Select appropriate collector
    collector_class = None
    if browser.lower() == "chrome":
        collector_class = ChromeCollector
    elif browser.lower() == "edge":
        collector_class = EdgeCollector
    elif browser.lower() == "firefox":
        collector_class = FirefoxCollector
    
    if collector_class is None:
        logger.error(f"Unknown browser: {browser}")
        return []
    
    # Collect from each profile
    for profile_path in profiles:
        try:
            logger.info(f"Collecting artifacts from {browser} profile: {profile_path.name}")
            collector = collector_class(profile_path, decrypt_enabled=decrypt_enabled)
            artifact = collector.collect_all()
            artifacts.append(artifact)
            logger.info(f"  - History: {len(artifact.history)} entries")
            logger.info(f"  - Cookies: {len(artifact.cookies)} entries")
            logger.info(f"  - Logins: {len(artifact.logins)} entries")
            logger.info(f"  - Downloads: {len(artifact.downloads)} entries")
            logger.info(f"  - Extensions: {len(artifact.extensions)} entries")
        except Exception as e:
            logger.error(f"Error collecting from {profile_path}: {e}")
            continue
    
    return artifacts


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Browser Forensics Automation Tool - Extract and analyze browser artifacts",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Extract from all browsers (Chrome, Edge, Firefox)
  python -m browser_forensics.cli --output report

  # Extract from specific browser
  python -m browser_forensics.cli --browser chrome --output chrome_report
  python -m browser_forensics.cli --browser edge --output edge_report
  python -m browser_forensics.cli --browser firefox --output firefox_report

  # Extract from Chrome, Edge, and Firefox together
  python -m browser_forensics.cli --browser all --output report

  # Extract with password decryption (Windows only, requires pywin32)
  python -m browser_forensics.cli --decrypt --output report

  # Extract from custom Firefox profile
  python -m browser_forensics.cli --browser firefox --profile-path "C:\\path\\to\\profile" --output report
        """
    )
    
    parser.add_argument(
        "--browser",
        choices=["chrome", "edge", "firefox", "all"],
        default="all",
        help="Browser to extract from: 'chrome', 'edge', 'firefox', or 'all' (default: all - collects from Chrome, Edge, and Firefox)"
    )
    
    parser.add_argument(
        "--output",
        "-o",
        type=str,
        default="browser_forensics_report",
        help="Output file prefix (default: browser_forensics_report)"
    )
    
    parser.add_argument(
        "--decrypt",
        action="store_true",
        help="Attempt to decrypt passwords (platform-specific, may require additional dependencies)"
    )
    
    parser.add_argument(
        "--json-only",
        action="store_true",
        help="Only export JSON report (skip HTML)"
    )
    
    parser.add_argument(
        "--html-only",
        action="store_true",
        help="Only export HTML report (skip JSON)"
    )
    
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Enable verbose logging"
    )
    
    parser.add_argument(
        "--profile-path",
        type=str,
        help="Custom profile path (overrides automatic profile detection for the specified browser)"
    )
    
    args = parser.parse_args()
    
    # Set logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Warn about decryption
    if args.decrypt:
        logger.warning("Password decryption enabled. This may require platform-specific dependencies.")
        logger.warning("On Windows, pywin32 is required. Decryption may fail on other platforms.")
    
    # Collect artifacts
    all_artifacts = []
    
    browsers_to_process = []
    if args.browser == "all":
        browsers_to_process = ["chrome", "edge", "firefox"]
    else:
        browsers_to_process = [args.browser]
    
    for browser in browsers_to_process:
        logger.info(f"Processing {browser}...")
        
        # If custom profile path is provided, use it
        if args.profile_path:
            if len(browsers_to_process) > 1:
                logger.warning("--profile-path specified with multiple browsers. Using custom path for all.")
            
            profile_path = Path(args.profile_path)
            if not profile_path.exists():
                logger.error(f"Profile path does not exist: {profile_path}")
                continue
            
            # Select appropriate collector
            collector_class = None
            if browser.lower() == "chrome":
                collector_class = ChromeCollector
            elif browser.lower() == "edge":
                collector_class = EdgeCollector
            elif browser.lower() == "firefox":
                collector_class = FirefoxCollector
            
            if collector_class is None:
                logger.error(f"Unknown browser: {browser}")
                continue
            
            try:
                logger.info(f"Collecting artifacts from {browser} profile: {profile_path.name}")
                collector = collector_class(profile_path, decrypt_enabled=args.decrypt)
                artifact = collector.collect_all()
                all_artifacts.append(artifact)
                logger.info(f"  - History: {len(artifact.history)} entries")
                logger.info(f"  - Cookies: {len(artifact.cookies)} entries")
                logger.info(f"  - Logins: {len(artifact.logins)} entries")
                logger.info(f"  - Downloads: {len(artifact.downloads)} entries")
                logger.info(f"  - Extensions: {len(artifact.extensions)} entries")
            except Exception as e:
                logger.error(f"Error collecting from {profile_path}: {e}")
        else:
            artifacts = collect_browser_artifacts(browser, decrypt_enabled=args.decrypt)
            all_artifacts.extend(artifacts)
    
    if not all_artifacts:
        logger.error("No artifacts collected. Exiting.")
        sys.exit(1)
    
    # Export reports
    output_path = Path(args.output)
    
    if not args.html_only:
        json_path = output_path.with_suffix(".json")
        if export_json(all_artifacts, json_path):
            logger.info(f"✓ JSON report saved to {json_path}")
        else:
            logger.error("Failed to export JSON report")
    
    if not args.json_only:
        html_path = output_path.with_suffix(".html")
        if export_html(all_artifacts, html_path):
            logger.info(f"✓ HTML report saved to {html_path}")
        else:
            logger.error("Failed to export HTML report")
    
    logger.info("Forensics collection complete!")


if __name__ == "__main__":
    main()

