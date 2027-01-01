"""Load this skill when an agent needs to search, track changes, download, upload, and update Google Drive files using solvedrive. It covers connecting to Drive, searching across My Drive and shared drives with Drive's query syntax, downloading file content and exporting Google Docs, replacing file content in place, and uploading, renaming, moving, and copying files and creating folders. Trash, deletion, and sharing are documented for reference but are not enabled by default.

Connections use the `GDrive` client, constructed from gclientid credentials: `creds = await oauth_creds(account='me@example.com')`, then `gd = GDrive(creds)`. `oauth_creds` is gclientid's function, re-exported by fastgws. Omit `scopes` to use the account's existing grant. The built-in gclientid presets that include Drive request full access (`https://www.googleapis.com/auth/drive`), but custom grants can be narrower. `await gd.about()` returns the signed-in account, with the address on its `email` attribute.

`oauth_creds` loads the token that gclientid stored for `account` under `~/.config/gclientid/`. When the token is missing or can no longer be refreshed, gclientid reads its stored `reauth` setting. With `reauth = true`, the default on a machine where `gclientid` provisioned the client, it runs `gclientid-auth` in the configured browser and waits for the user to approve. Otherwise it raises `ValueError` naming the `gclientid-auth` command. Show that command to the user and ask them to run it. Pass `reauth=False` to force the error instead of a browser flow.

    creds = await oauth_creds(account='me@example.com')
    gd = GDrive(creds)

Everything in Drive is a **file**: documents, images, even folders (a folder is a file with a special `mimeType`). Files live in drives: your personal My Drive, plus any shared drives you're a member of. solvedrive wraps the API in a handful of types:

- **GDrive**: the signed-in account, holding auth, `about`, `upload`, `create_folder`, cross-drive `search_files`, and `list_drives`.
- **Drive**: one drive, either My Drive (id `root`) or a shared drive. It reports your `role`, fetches its `root` folder, and scopes `search_files` to its contents.
- **File**: id plus metadata, with content accessed via `download` and updated via `replace`. The API returns partial resources, so a `File` carries our default fields (`name`, `mimeType`, `size`, `modifiedTime`, `parents`, `trashed`, `webViewLink`); anything else needs `fields=` at search time or `await f.refresh(fields=...)`.
- **Folder**: a `File` subclass adding `ls` and `upload` into itself.
- **Files** and **Drives**: collections with table reprs; `Files` adds batch operations and folder sizes, `Drives` searches across selected drives.

Reprs render file names as links opening the file in Drive, so include them when reporting results to the user.

`await` network methods except `search_files_iter` (use `async for`). `Files.du` works locally.

# Searching

Search uses Drive's own query syntax. Common operators: `name = 'report.pdf'`, `name contains 'report'`, `fullText contains 'budget'`, `mimeType = 'application/pdf'`, `mimeType contains 'google-apps'` (Google-native files), `'<folder-id>' in parents`, `'user@example.com' in owners`, and date filters like `modifiedTime > '2026-01-01'`. Combine them with `and`/`or`/`not`.

    fs = await gd.search_files("name contains 'report' and trashed=false", max_results=20)

`gd.search_files` covers every drive you can see. To search one drive, take a `Drive` from `list_drives` and call its `search_files`. My Drive's scope is the `user` corpus, which also includes files shared directly with you, since the API offers no My-Drive-only scope.

Trashed files match too unless you exclude them, so almost every query wants `and trashed=false`.

`folder.ls(q=None)` searches within a folder (already excluding trashed), and `File.fetch(gd, id)` gets one file when its id is already known.

Search is keyword-driven and is not proof of absence. If a query comes back empty, try alternate terms (partial names, `fullText contains`, owners, likely parent folders) before concluding something isn't there.

# Downloading

`await f.download()` returns the file's bytes; pass `save=` a directory or filename to also write them to disk. Google-native files (Docs, Sheets, Slides, Drawings) have no bytes of their own, so `download` exports them instead: docx for Docs, xlsx for Sheets, pptx for Slides, png for Drawings, or any supported `mime=` you ask for. Exports are capped at 10MB by the API.

    data = await f.download()
    await f.download(save='~/Downloads')
    pdf = await doc.download(mime='application/pdf')

`mime=` is only for Google-native files; a regular file's bytes are returned as-is, and asking to convert one raises an error.

# Uploading and folders

`upload` sends a local path (or bytes plus a `name`) to Drive, returning the new `File`. Content type is guessed from `path` or `name` unless `mime=` is given, and `folder=` targets a destination (default: My Drive root). Content is read into memory and sent in one request, so available memory caps upload size.

    f = await gd.upload('report.pdf', folder=folder)
    f = await gd.upload(data=b'...', name='notes.txt')

`await gd.create_folder(name, parent=None)` makes a folder, and `await folder.upload(...)` drops files straight into one. Drive allows duplicate names, so uploading twice makes two files rather than overwriting.

To update a file in place instead of creating a duplicate, `await f.replace(path=...)` or `await f.replace(data=b'...')` keeps the file's id and returns the updated `File`. Regular files keep `self.mimeType` and reject `mime=`. Google-native files import the uploaded content into the existing doc: pass `mime=`, a `path` with a known extension, or `data` with a detectable binary format (image or PDF). Folders raise `ValueError`.

    await f.replace('report_v2.pdf')
    await f.replace(data=b'updated notes')
    await doc.replace(data=b'# Title', mime='text/markdown')

# Drives

- `await gd.list_drives()`: `Drives` table, My Drive (`root`, role `owner`) then shared drives you belong to. `admin=True`: domain's shared drives only, requires Workspace admin rights. Listing a drive doesn't grant access to its contents.
- Shared drives belong to an organization, not an individual. `d.role` infers your role from capabilities (`organizer`, `fileOrganizer`, `writer`, `commenter`, fallback `reader`), not direct membership. `await d.root` is a `Folder` with the usual `upload` and `ls`.
- Manage shared drive memberships with `fastgws.admin.WorkspaceAdmin`. Creating and deleting drives still requires the raw client (`gd.drives`). Get explicit user approval before changing memberships or creating or deleting drives.
- Select drives by any matching file: `ds = await drives.where_files(q)`. `await ds.search_files(q)` collects (Drive, Files) pairs. `async for drive, fs in ds.search_files_iter(q)` yields each drive as it finishes. Both include empty results. `max_results` is per drive.
- Folder sizes: `fs = await d.search_files("trashed=false", max_results=None)` then `fs.du(depth=1)`. Keep folders in the results: aggregation walks returned parents only. Groups use IDs, not names. Shortcuts excluded; missing sizes counted separately.
- Change tracking: save `token = await d.change_token()` before copying. `changes, next_token = await d.changes(token)` reads all pages. Save `next_token` for the same account and drive only after processing the changes.
- Check `c.removed` before using `c.file` (a `File` or `Folder` when present). Loss of access and deletion both count as removal. Use `c.fileId` for file removals and `c.file.trashed` for trash. My Drive tracks its own hierarchy.

# Organizing

`await f.rename(name)` renames; `await f.move(folder)` reparents; both update and return `f`. `await f.copy(name=None, folder=None)` copies server-side and returns the new `File`. Like `upload` and `replace`, these writes are enabled by default (`replace` overwrites in place; Drive keeps revision/version history). Trash, permanent deletion, and sharing are disabled by default.

# Trash and deleting (not enabled by default)

Drive treats these differently: `await f.trash()` flips the `trashed` flag, recoverable via `await f.untrash()` for 30 days before Drive purges it; `await f.delete()` is permanent and immediate, skipping the trash. Deleting a folder deletes everything inside it.

# Sharing (not enabled by default)

`await f.share(email=None, role='reader', notify=False)` grants access, either to an email address or to anyone-with-the-link when no email is given, after which `f.webViewLink` is shareable. `await f.permissions` (a property, no parens) lists the current grants, and `await f.unshare(permission_id)` revokes one. Sharing exposes the user's data outward, so treat it as strictly opt-in.

# Collection operations

A `Files` collection acts on every file it holds: `await fs.refresh()` re-fetches each file's metadata, and `trash`/`untrash`/`delete` (not enabled by default) act on the whole collection, so a search result can be acted on as a unit. The requests run concurrently, a bounded number at a time.

# Gotchas

Use `await f.permissions` for the async permissions property.

The API returns partial resources: only the default fields are present unless asked for. An unexpectedly missing attribute usually means the field wasn't requested rather than empty. `await f.refresh(fields=...)` fills it in.

`size` is a byte count encoded as a string. Use it when present, including for Google-native files. A missing size is unknown, not zero.

Searches match trashed files unless the query excludes them with `trashed=false`.

For permission failures, check the granted scopes. A custom gclientid grant may include only `drive.readonly` for Drive. Independently, pyskills blocks methods outside this module's allow list before any request is made.

Changes propagate with a small delay: a fresh upload or drive can be missing from a listing or search for a moment, so retry briefly before concluding it's absent.
"""
from pyskills.core import allow
from solvedrive.core import GDrive, Drive, File, Folder, Files, Drives
from fastgws.auth import oauth_creds

__all__ = ['GDrive', 'Drive', 'File', 'Folder', 'Files', 'Drives', 'oauth_creds']

allow({GDrive: ['__init__', 'about', 'search_files', 'upload', 'create_folder', 'list_drives'], Drive: ['search_files', 'change_token', 'changes'],
    File: ['refresh', 'fetch', 'download', 'replace', 'rename', 'move', 'copy'], Folder: ['ls', 'upload'],
    Files: ['refresh', 'du'], Drives: ['where_files', 'search_files', 'search_files_iter']})
