# Writing good modules: structure, documentation and versioning

Writing a module that works for you is easy. Writing one that other people can pick up, understand and upgrade safely takes a little more discipline: a predictable layout, clear inputs and outputs, documentation, tests and honest version numbers. Those habits are what turn a folder of `.tf` files into something a team can depend on.

A good module is a well-packaged product: a clear label, instructions inside, and a version on the box.

## Standard structure

```text
web/
├── main.tf          # resources
├── variables.tf     # inputs
├── outputs.tf       # outputs
├── versions.tf      # required_version and required_providers
├── README.md        # what it does, inputs, outputs, an example
├── examples/
│   └── basic/       # a small root module that calls this one
├── tests/
│   └── web.tftest.hcl
└── modules/         # nested modules, if any
```

Terraform doesn't require these file names: it reads every `.tf` file in the folder. But a reader who opens any module and finds the same layout knows where to look. Bigger modules can split `main.tf` by topic.

## Small and focused

A module should do one job well: a web service, a network, a storage bucket with its policies. Give it **sensible defaults**, so the simplest call needs only a few inputs, and **clear names**, so `external_port` says more than `port2`. If a module keeps growing flags to switch whole parts on and off, it is probably two modules.

## No provider blocks

A reusable module should not contain `provider` blocks. The caller decides the region, the credentials and the endpoint; the module inherits the caller's providers or receives aliases through `providers = {}`. The module only declares what it needs, with a **minimum** version:

```hcl
terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = ">= 4.0"
    }
  }
}
```

A minimum rather than an exact pin leaves room for callers to upgrade; the caller's lock file decides the exact version.

## Documentation

Give every variable and output a `description`. Describe what the module creates, its inputs and outputs, and include a short example. Tools such as **terraform-docs** read the descriptions and generate the input and output tables for the README, so the documentation stays in step with the code.

## Versioning

Publish releases with **semantic versions**, tagged in Git:

- **MAJOR** (2.0.0): a breaking change. Callers must change something: a removed input, a renamed output, a resource that will be replaced.
- **MINOR** (1.3.0): a new feature that doesn't break existing callers, such as a new optional input.
- **PATCH** (1.2.4): a fix with no change to the interface.

Keep a **changelog** that says what changed in each release and what callers need to do. Save breaking changes for major versions.

To retire an input or output gently, mark it **deprecated** (since Terraform 1.15) before removing it:

```hcl
variable "port" {
  type        = number
  default     = null
  description = "Deprecated. Use external_port."
  deprecated  = "Use external_port instead. port will be removed in 2.0.0."
}
```

A caller who still sets it sees a warning:

```text
Warning: Deprecated variable got a value

Use external_port instead. port will be removed in 2.0.0.
```

Callers have a whole minor release to move, and the removal in 2.0.0 surprises nobody.

Deprecation works for outputs too: a caller that reads a deprecated output gets a warning in the same way. Use the message to say what to use instead and in which version the old name goes away.

## Publishing

Modules can be shared from Git with tags, or published to a registry. The public Terraform Registry expects a repository named `terraform-PROVIDER-NAME`, for example `terraform-docker-web`, the standard structure, and version tags such as `v1.2.0`. Private registries, such as the one in HCP Terraform, follow similar rules and are visible only to your organisation.

## Testing

Put tests in `tests/` and run them with `terraform test`. Plan-mode tests check that inputs produce the expected resources; apply-mode tests create real objects and destroy them afterwards. Test the examples too, so the README never shows code that doesn't work.

## Worked example

A team's web module started as a copy of one service's files. They split it into the standard files, add descriptions, generate the README with terraform-docs, add a test, and tag `v1.0.0`. Later they rename `port` to `external_port`: version 1.1.0 adds the new input and marks the old one deprecated, and 2.0.0 removes it, with both steps in the changelog.

## Try it

You need Terraform.

1. Lay out a module folder with the standard files and an `examples/basic` root that calls it.
2. Add a `description` to every variable and output.
3. Add a variable with `deprecated = "..."`, set it from the example, and run `terraform validate` there. Read the warning.
4. Write the next three version numbers for a patch, a new optional input and a removed input.
5. Clean up: delete the folder if it was only practice.

## Common mistakes

- Putting `provider` blocks inside a reusable module.
- Pinning an exact provider version in a module instead of a minimum.
- Releasing a breaking change as a minor or patch version.
- Removing an input without a deprecation period.
- Leaving variables and outputs without descriptions.

## Key terms

- **Standard structure**: main, variables, outputs and versions files, plus README, examples and tests.
- **Semantic versioning**: MAJOR.MINOR.PATCH, where MAJOR means breaking.
- **deprecated**: an argument on variables and outputs that warns callers.
- **terraform-docs**: a tool that generates module documentation from descriptions.
- **Changelog**: a record of what changed in each release.
