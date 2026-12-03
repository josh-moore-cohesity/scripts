# Pause or Resume Data Isolation Vaulting Using Python

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`pauseResumeVaulting.py` pauses or resumes Data Isolation vaulting by commenting out or uncommenting the entries in the crontab of the user that runs it. It does not call any Cohesity API: vaulting is paused by editing the cron jobs that trigger it. The script needs to be run from the orchestration VM as well as the Master VM, as the user where the cron job(s) are configured.

Before any change, the script saves a backup copy of the current crontab, then installs the modified crontab with the `crontab` command.

## Requirements

* Python (see Notes on the Python version)
* Linux/Unix with the `crontab` command
* No additional Python modules are needed (the script uses only the standard library); `pyhesity.py` and `requests` are not used
* Run as the user that owns the vaulting cron job(s), on the orchestration VM and on the Master VM

## Components

* `pauseResumeVaulting.py` - the main script

## Usage

The script takes one positional argument, `pause` or `resume`. There are no other options.

### Pause Vaulting

Comments out every active line in the user's crontab:

```
python pauseResumeVaulting.py pause
```

### Resume Vaulting

Uncomments every commented line in the user's crontab:

```
python pauseResumeVaulting.py resume
```

## Parameters

| Argument | Description |
| --- | --- |
| pause | (required, or `resume`) Comment out all non-empty, non-comment crontab lines |
| resume | (required, or `pause`) Remove the leading `#` (and one following space) from all commented crontab lines |

## What Is Changed

* The crontab of the user running the script is replaced with the modified version.
* `pause` adds `# ` in front of every line that is not blank and not already a comment. Existing comments and blank lines are left as they are.
* `resume` removes the first `#` (and one space after it, if present) from every line that starts with `#`.
* A backup of the crontab as it was before the change is written to `~/crontab.backup.<yyyymmdd-hhmmss>` in the user's home directory, and the path is printed. To go back, run `crontab ~/crontab.backup.<timestamp>`.
* There is no preview or dry-run option.

## Notes

* **The script acts on the whole crontab, not just vaulting entries.** `pause` comments out every active line and `resume` uncomments every commented line, including real comments and any lines that were disabled before the pause. Review the crontab (and the backup) before using it on a crontab that holds anything other than the vaulting job(s).
* After `resume`, descriptive comment lines will also have their `#` removed. A line of plain text in a crontab is not a valid entry, so the crontab may be rejected when installed, or run unexpected commands. Keep the crontab for vaulting free of free-text comments, or restore from the backup.
* If the user has no crontab, an empty backup file is written and an empty crontab is installed.
* The backup is written before the action argument is checked, so an invalid argument (other than a wrong number of arguments) still leaves a backup file behind and exits with an error without changing the crontab.
* **Python version:** the script installs the crontab by passing a text string to `Popen.communicate()` without text mode. On Python 3 this raises `TypeError: a bytes-like object is required, not 'str'` at the install step, so the crontab is not changed (a backup file is still written). The script contains Python 2 compatibility handling and the `#!/usr/bin/env python` line, so it is intended for the Python 2 interpreter available on the VMs. Test it on your system before relying on it.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Security/Vaulting/pauseResumeVaulting.py
```
