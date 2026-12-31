// The Admin App's landing page: what THIS system is, from the readme's TL;DR (rendered by /project_summary,
// api/api_discovery/project_summary.py), then an optional dashboard, then a line of links for developers.
// To change the summary, edit the TL;DR at the top of readme.md: "What it is" and the key image.

const link = 'class="custom" style="color: #3f51b5" rel="nofollow" target="_blank"';

// the summary frame grows to fit its content (it is same-origin); again after Mermaid has drawn
const fit = "var f=this;function h(){try{f.style.height=(f.contentWindow.document.documentElement.scrollHeight+10)+'px'}catch(e){}};" +
            "h();setTimeout(h,800);setTimeout(h,2500)";

const summary =
    '<iframe id="iframeProjectSummary" src="/project_summary" onload="' + fit + '" ' +
    '        style="border: none; width: 100%; height: 300px;"></iframe>';

// WORK QUEUES: a process project's task tables (api/api_discovery/work_queues.py); hidden when the project has none
const queues =
    '<iframe id="iframeWorkQueues" src="/work_queues" onload="' +
    "var b=this.contentWindow.document.body;if(!b||!b.children.length){this.style.display='none'}else{" + fit + "}" + '" ' +
    '        style="border: none; width: 100%; height: 0px;"></iframe>';

// DASHBOARD: empty unless the project has one. To add it (docs/context/queries_dashboards.md, Part 2 step 3):
// const dashboard = '<div class="dashboard-iframe"><iframe id="iframeTargetDashboard" src="/dashboard" style="border: none; width: 100%; height: 420px;"></iframe></div>';
const dashboard = '';

// Top-level names here are globals of the Admin App page: never 'links' (its index.html declares it,
// and a second declaration stops this whole script, so the app shows its generic welcome instead).
const dev_links =
    '<div style="margin: 0.5em 1em; font-size: 0.9em;">' +
    '   Use the menu on the left to browse and edit the data; the rules check every change. ' +
    '   For developers: the <a ' + link + ' href="/api">API (Swagger)</a>, ' +
    '   <a ' + link + ' href="/.well-known/mcp.json">MCP discovery</a> for AI agents, ' +
    '   how to <a ' + link + ' href="https://apilogicserver.github.io/Docs/Admin-Customization/">customize this app</a>, ' +
    '   and <a ' + link + ' href="/stop">stop the server</a>.' +
    '</div>';

// The Live Demo (ui/tour/index.html, served by api/api_discovery/tour.py). A relative link, so it also works in Codespaces.
// It opens in this window: VS Code's own browser can block new tabs. Not shown when the demo itself is framing this app.
var in_tour = false;
try { in_tour = window.parent !== window && window.parent.location.pathname.startsWith('/tour'); } catch (e) {}
const tour_link = in_tour ? '' :
    '<div style="margin: 0.5em 1em 1em; font-size: 1.1em;">' +
    '   <a class="custom" style="color: #3f51b5" href="/tour"><b>Run the Live Demo</b></a>: ' +
    '   see an Order move from sales, to approval, to the warehouse, and the rules behind it. Best in a wide window.' +
    '</div>';

const sla_doc =
    '<div class="MuiTypography-root jss4" style="color: rgba(0, 0, 0, 0.66)">' +
    tour_link + summary + queues + dashboard + dev_links +
    '</div>';


function getContent(){
    return sla_doc;
}
