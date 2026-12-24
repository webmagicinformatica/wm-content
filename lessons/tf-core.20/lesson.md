# Explicit dependencies: depends_on and the dependency graph

Terraform decides the order of work from a **dependency graph**. Most of the time you never think about it: when one resource refers to another, Terraform knows which comes first. But sometimes an object needs another one to exist without using any of its values. Terraform can't see that kind of **hidden dependency**, and the run can fail or behave unpredictably. `depends_on` is how you tell it.

## Implicit dependencies come from references

```hcl
resource "docker_container" "web" {
  name  = "demo-dep-web"
  image = docker_image.nginx.image_id
}
```

`image = docker_image.nginx.image_id` is a reference. Terraform reads it, draws an edge from the container to the image, and creates the image first. Resources with no path between them are created **in parallel**. This is the normal, preferred way to express order, because the dependency is visible in the value itself.

## Hidden dependencies

A hidden dependency is a real ordering need with no reference to carry it. Typical cases:

- an application needs an access policy or permission to be in place before it starts, but never reads anything from the policy;
- a container mounts a directory, and a file in that directory must exist first;
- a service needs a database schema to be created by another resource, but only connects by a fixed name.

With nothing in the configuration linking the two, Terraform may create them at the same time, and the first run fails or comes up in a broken state, while a second run "fixes itself". That pattern is a strong sign of a missing dependency.

## depends_on

```hcl
resource "local_file" "index" {
  filename = "${path.module}/site/index.html"
  content  = "<h1>Hello</h1>"
}

resource "docker_container" "web" {
  name  = "demo-dep-web"
  image = docker_image.nginx.image_id

  volumes {
    host_path      = abspath("${path.module}/site")
    container_path = "/usr/share/nginx/html"
    read_only      = true
  }

  # The page must exist before nginx starts, but no attribute
  # of local_file.index is used above, so say it explicitly.
  depends_on = [local_file.index]
}
```

`depends_on` is a meta-argument that takes a **list of references** to whole resources, data sources or modules (not attributes). It works on resources, data sources and module blocks. Each entry adds an explicit edge to the graph.

Think of it as a note on the fridge: "don't start dinner before the shopping is in", when nothing in the recipe itself says so.

## The costs

`depends_on` is a blunt tool. Terraform knows that one object depends on the other, but not on *what*, so it has to be conservative:

- Plans become more cautious. If anything in the dependency changes, Terraform may treat more of the dependent object's values as unknown until apply.
- A **data source** with `depends_on` is read later. When its dependency has pending changes, the read moves to apply, and every value derived from it shows as `(known after apply)` in the plan.
- On a module, `depends_on` applies to everything inside the module, which can delay or widen far more than you intended.

So prefer a reference whenever one exists. If the dependent resource can use any attribute of the other one, such as a name or ID, use it: the order then follows automatically and precisely.

## Reading the graph

`terraform graph` prints the dependency graph in the **DOT** language:

```text
"docker_container.web" -> "docker_image.nginx";
"docker_container.web" -> "local_file.index";
```

Each arrow means "depends on". You can render the output with Graphviz, for example `terraform graph | dot -Tsvg > graph.svg`, and open the picture. For small configurations, reading the arrows directly is often enough. If the edge you expect is missing, the dependency is hidden.

In the example, applying shows the image and the file being created at the same time, because they don't depend on each other, and the container only after both are complete.

## Worked example

A team's first apply of a new service often fails: the app starts before its access policy exists and crashes, and the second apply works. Running `terraform graph` shows no arrow between the app and the policy. They add `depends_on = [the policy]` to the app with a one-line comment explaining why, and the graph now has the edge. The next fresh environment comes up in one run.

## Try it

You need Terraform and Docker.

1. Save the `local_file` and container example above, plus a `docker_image` for `nginx:latest`, with `kreuzwerker/docker` `~> 4.7` and `hashicorp/local` `~> 2.9`. Run `terraform init`.
2. Run `terraform graph` and find the two arrows from the container.
3. Remove the `depends_on` line and run `terraform graph` again. One arrow is gone.
4. Put it back and run `terraform apply`. Watch the creation order.
5. Clean up: run `terraform destroy`.

## Common mistakes

- Adding `depends_on` where a reference would do. It makes plans less precise for no benefit.
- Writing an attribute, such as `local_file.index.id`, inside `depends_on`. It takes whole objects.
- Putting `depends_on` on a whole module when only one resource inside needs it.
- Leaving `depends_on` without a comment. The next reader can't tell why it's there, or whether it's still needed.
- Assuming resources are created top to bottom in file order. Order comes only from the graph.

## Key terms

- **Dependency graph**: the order Terraform builds from references and `depends_on`.
- **Implicit dependency**: an edge created by referring to another object's attribute.
- **Hidden dependency**: a real ordering need with no reference to show it.
- **depends_on**: a meta-argument that adds explicit edges.
- **DOT**: the text graph format `terraform graph` prints.
