

return {
  {
    "obsidian-nvim/obsidian.nvim",
    version = "*",

    dependencies = {
      "nvim-lua/plenary.nvim",
      "nvim-telescope/telescope.nvim",
    },

    opts = {
      legacy_commands = false,

      workspaces = {
        {
          name = "Zarch",
          path = "~/Documents/obsidian/Zarch",
        },
      },

      picker = {
        name = "telescope.nvim",
      },
    },
  },
}

