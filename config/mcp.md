# MCP 接入说明

本项目默认使用卖家精灵 MCP（或 Sorftime MCP）作为只读数据源。MCP 只允许用于市场、品类、关键词、ASIN 等数据查询与分析，禁止调用任何平台写操作。

## 环境变量约定

在本地 shell 或安全的环境变量管理器中设置：

```bash
export SELLERSPRITE_MCP_URL="https://example.invalid/mcp"
export SELLERSPRITE_MCP_API_KEY="replace-with-local-secret"
```

- `SELLERSPRITE_MCP_URL`：卖家精灵 MCP 的 Streamable HTTP 地址。真实地址不要提交到仓库。
- `SELLERSPRITE_MCP_API_KEY`：卖家精灵 MCP 的访问令牌。必须只存在于本地环境变量或安全密钥管理器中。

如果使用 Sorftime MCP，可采用同样模式增加：

```bash
export SORFTIME_MCP_URL="https://example.invalid/mcp"
export SORFTIME_MCP_API_KEY="replace-with-local-secret"
```

## Codex 配置方式

Codex 的 MCP 配置位于 `~/.codex/config.toml`，也可以在可信项目中使用项目级 `.codex/config.toml`。本仓库不提交真实 MCP 配置文件，避免泄露地址或密钥。

Streamable HTTP MCP server 在 Codex 中使用 `url` 配置；Bearer Token 使用 `bearer_token_env_var` 指向环境变量。

本地配置示例：

```toml
[mcp_servers.sellersprite]
url = "https://example.invalid/mcp"
bearer_token_env_var = "SELLERSPRITE_MCP_API_KEY"
startup_timeout_sec = 20
tool_timeout_sec = 120
enabled = true
default_tools_approval_mode = "prompt"
```

配置后，在 Codex 中使用 `/mcp` 检查服务器是否可用。

## 只读工具策略

接入后先查看 MCP 暴露的工具清单，只启用读取、搜索、分析类工具。若 MCP 暴露上架、调价、广告、库存、Listing 修改等写操作工具，必须在本地配置中禁用或不要启用。

示例（工具名需按实际 MCP 返回值调整）：

```toml
[mcp_servers.sellersprite]
url = "https://example.invalid/mcp"
bearer_token_env_var = "SELLERSPRITE_MCP_API_KEY"
enabled_tools = ["search", "read", "analyze"]
disabled_tools = ["create_listing", "update_price", "update_ads", "update_inventory"]
```

## 密钥纪律

- 不要把真实 URL、API Key、Bearer Token、Cookie 或后台导出凭证写入仓库。
- 不要把 `.env` 文件提交到仓库。
- 报告中不得输出密钥、完整令牌或可复用的认证头。
- 如果 MCP 查询得到事实性费用、税费或合规要求，报告必须标注来源；若 `references/` 未覆盖，则输出"需人工核实"。

