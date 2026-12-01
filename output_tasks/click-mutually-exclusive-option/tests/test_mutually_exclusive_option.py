import click
from click.testing import CliRunner


def test_mutually_exclusive_init():
    opt_empty = click.Option(["--foo"])
    assert opt_empty.mutually_exclusive_with == ()

    opt_str = click.Option(["--foo"], mutually_exclusive_with="bar")
    assert opt_str.mutually_exclusive_with == ("bar",)

    opt_seq = click.Option(["--foo"], mutually_exclusive_with=["bar", "baz"])
    assert opt_seq.mutually_exclusive_with == ("bar", "baz")


def test_mutually_exclusive_both_flags_error(runner):
    @click.command()
    @click.option("--apple", is_flag=True, mutually_exclusive_with=["banana"])
    @click.option("--banana", is_flag=True, mutually_exclusive_with=["apple"])
    def cli(apple, banana):
        click.echo(f"apple={apple}, banana={banana}")

    res = runner.invoke(cli, ["--apple", "--banana"])
    assert res.exit_code == 2
    assert "Option '--apple' is mutually exclusive with '--banana'." in res.output

    res = runner.invoke(cli, ["--banana", "--apple"])
    assert res.exit_code == 2
    assert "is mutually exclusive with" in res.output


def test_mutually_exclusive_single_sided_declaration(runner):
    @click.command()
    @click.option("--apple", is_flag=True, mutually_exclusive_with=["banana"])
    @click.option("--banana", is_flag=True)
    def cli(apple, banana):
        click.echo(f"apple={apple}, banana={banana}")

    res = runner.invoke(cli, ["--apple", "--banana"])
    assert res.exit_code == 2
    assert "Option '--apple' is mutually exclusive with '--banana'." in res.output

    res = runner.invoke(cli, ["--banana", "--apple"])
    assert res.exit_code == 2
    assert "Option '--apple' is mutually exclusive with '--banana'." in res.output


def test_mutually_exclusive_single_flag_success(runner):
    @click.command()
    @click.option("--apple", is_flag=True, mutually_exclusive_with=["banana"])
    @click.option("--banana", is_flag=True)
    def cli(apple, banana):
        click.echo(f"apple={apple}, banana={banana}")

    res = runner.invoke(cli, ["--apple"])
    assert res.exit_code == 0
    assert res.output.strip() == "apple=True, banana=False"

    res = runner.invoke(cli, ["--banana"])
    assert res.exit_code == 0
    assert res.output.strip() == "apple=False, banana=True"

    res = runner.invoke(cli, [])
    assert res.exit_code == 0
    assert res.output.strip() == "apple=False, banana=False"


def test_mutually_exclusive_with_values(runner):
    @click.command()
    @click.option("--file", "-f", mutually_exclusive_with="text")
    @click.option("--text", "-t", mutually_exclusive_with="file")
    def cli(file, text):
        click.echo(f"file={file}, text={text}")

    res = runner.invoke(cli, ["--file", "a.txt"])
    assert res.exit_code == 0
    assert res.output.strip() == "file=a.txt, text=None"

    res = runner.invoke(cli, ["--text", "hello"])
    assert res.exit_code == 0
    assert res.output.strip() == "file=None, text=hello"

    res = runner.invoke(cli, ["-f", "a.txt", "-t", "hello"])
    assert res.exit_code == 2
    assert "is mutually exclusive with" in res.output


def test_mutually_exclusive_does_not_conflict_with_unsupplied_default(runner):
    @click.command()
    @click.option("--raw", is_flag=True, mutually_exclusive_with=["format"])
    @click.option("--format", default="json")
    def cli(raw, format):
        click.echo(f"raw={raw}, format={format}")

    res = runner.invoke(cli, ["--raw"])
    assert res.exit_code == 0
    assert res.output.strip() == "raw=True, format=json"

    res = runner.invoke(cli, ["--raw", "--format", "yaml"])
    assert res.exit_code == 2
    assert "Option '--raw' is mutually exclusive with '--format'." in res.output


def test_mutually_exclusive_skips_prompt(runner):
    @click.command()
    @click.option("--apple", prompt=True, mutually_exclusive_with=["banana"])
    @click.option("--banana")
    def cli(apple, banana):
        click.echo(f"apple={apple}, banana={banana}")

    # When --banana is provided, --apple prompt must be skipped
    res = runner.invoke(cli, ["--banana", "cavendish"])
    assert res.exit_code == 0
    assert res.output.strip() == "apple=None, banana=cavendish"

    # When --banana is not provided, --apple prompts
    res = runner.invoke(cli, [], input="honeycrisp\n")
    assert res.exit_code == 0
    assert "apple=honeycrisp, banana=None" in res.output


def test_mutually_exclusive_with_envvar(runner):
    @click.command()
    @click.option("--apple", envvar="TEST_APPLE", mutually_exclusive_with=["banana"])
    @click.option("--banana", envvar="TEST_BANANA")
    def cli(apple, banana):
        click.echo(f"apple={apple}, banana={banana}")

    res = runner.invoke(cli, [], env={"TEST_APPLE": "1"})
    assert res.exit_code == 0
    assert res.output.strip() == "apple=1, banana=None"

    res = runner.invoke(cli, [], env={"TEST_APPLE": "1", "TEST_BANANA": "1"})
    assert res.exit_code == 2
    assert "Option '--apple' is mutually exclusive with '--banana'." in res.output


def test_mutually_exclusive_flag_name_resolution(runner):
    @click.command()
    @click.option("--input-json", is_flag=True, mutually_exclusive_with=["--input-yaml"])
    @click.option("--input-yaml", is_flag=True)
    def cli(input_json, input_yaml):
        click.echo(f"json={input_json}, yaml={input_yaml}")

    res = runner.invoke(cli, ["--input-json", "--input-yaml"])
    assert res.exit_code == 2
    assert "Option '--input-json' is mutually exclusive with '--input-yaml'." in res.output


def test_mutually_exclusive_multiple_conflicts(runner):
    @click.command()
    @click.option("--all-items", is_flag=True, mutually_exclusive_with=["include", "exclude"])
    @click.option("--include")
    @click.option("--exclude")
    def cli(all_items, include, exclude):
        click.echo(f"all={all_items}, inc={include}, exc={exclude}")

    res = runner.invoke(cli, ["--all-items", "--include", "foo"])
    assert res.exit_code == 2
    assert "Option '--all-items' is mutually exclusive with '--include'." in res.output

    res = runner.invoke(cli, ["--all-items", "--exclude", "bar"])
    assert res.exit_code == 2
    assert "Option '--all-items' is mutually exclusive with '--exclude'." in res.output
