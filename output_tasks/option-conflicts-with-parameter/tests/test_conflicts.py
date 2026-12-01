import click
import pytest
from click.testing import CliRunner


def test_option_conflicts_with_attribute_initialization():
    opt_none = click.Option(["--foo"])
    assert opt_none.conflicts_with is None

    opt_str = click.Option(["--foo"], conflicts_with="bar")
    assert opt_str.conflicts_with == ("bar",)

    opt_list = click.Option(["--foo"], conflicts_with=["bar", "baz"])
    assert opt_list.conflicts_with == ("bar", "baz")

    opt_set = click.Option(["--foo"], conflicts_with={"bar"})
    assert opt_set.conflicts_with == ("bar",)


def test_option_conflicts_with_mutual_exclusion(runner):
    @click.command()
    @click.option("--foo", conflicts_with="bar")
    @click.option("--bar")
    def cli(foo, bar):
        click.echo(f"foo={foo}, bar={bar}")

    # Passing only --foo succeeds
    res = runner.invoke(cli, ["--foo", "1"])
    assert res.exit_code == 0
    assert res.output == "foo=1, bar=None\n"

    # Passing only --bar succeeds
    res = runner.invoke(cli, ["--bar", "2"])
    assert res.exit_code == 0
    assert res.output == "foo=None, bar=2\n"

    # Neither passed succeeds
    res = runner.invoke(cli, [])
    assert res.exit_code == 0
    assert res.output == "foo=None, bar=None\n"

    # Both passed fails
    res = runner.invoke(cli, ["--foo", "1", "--bar", "2"])
    assert res.exit_code == 2
    assert "Option 'foo' conflicts with 'bar'." in res.output

    # Reverse order also fails
    res = runner.invoke(cli, ["--bar", "2", "--foo", "1"])
    assert res.exit_code == 2
    assert "Option 'foo' conflicts with 'bar'." in res.output


def test_option_conflicts_with_flag_syntax(runner):
    @click.command()
    @click.option("--foo", conflicts_with="--bar")
    @click.option("--bar")
    def cli(foo, bar):
        pass

    res = runner.invoke(cli, ["--foo", "1", "--bar", "2"])
    assert res.exit_code == 2
    assert "Option 'foo' conflicts with 'bar'." in res.output


def test_option_conflicts_with_multiple_targets(runner):
    @click.command()
    @click.option("--foo", conflicts_with=["bar", "baz"])
    @click.option("--bar")
    @click.option("--baz")
    def cli(foo, bar, baz):
        click.echo("ok")

    res = runner.invoke(cli, ["--bar", "1", "--baz", "2"])
    assert res.exit_code == 0
    assert res.output == "ok\n"

    res = runner.invoke(cli, ["--foo", "1", "--bar", "2"])
    assert res.exit_code == 2
    assert "Option 'foo' conflicts with 'bar'." in res.output

    res = runner.invoke(cli, ["--foo", "1", "--baz", "3"])
    assert res.exit_code == 2
    assert "Option 'foo' conflicts with 'baz'." in res.output


def test_option_conflicts_with_default_values(runner):
    @click.command()
    @click.option("--foo", conflicts_with="bar")
    @click.option("--bar", default="default_bar")
    def cli(foo, bar):
        click.echo(f"foo={foo}, bar={bar}")

    # Even though --bar has a default, user only supplied --foo, so no conflict
    res = runner.invoke(cli, ["--foo", "1"])
    assert res.exit_code == 0
    assert res.output == "foo=1, bar=default_bar\n"

    # When user explicitly passes both, conflict triggers
    res = runner.invoke(cli, ["--foo", "1", "--bar", "custom"])
    assert res.exit_code == 2
    assert "Option 'foo' conflicts with 'bar'." in res.output


def test_option_conflicts_with_envvar(runner):
    @click.command()
    @click.option("--foo", conflicts_with="bar", envvar="FOO_OPT")
    @click.option("--bar", envvar="BAR_OPT")
    def cli(foo, bar):
        pass

    res = runner.invoke(cli, ["--foo", "1"], env={"BAR_OPT": "from_env"})
    assert res.exit_code == 2
    assert "Option 'foo' conflicts with 'bar'." in res.output


def test_option_conflicts_with_argument(runner):
    @click.command()
    @click.option("--all-items", is_flag=True, conflicts_with="item")
    @click.argument("item", required=False)
    def cli(all_items, item):
        pass

    res = runner.invoke(cli, ["--all-items"])
    assert res.exit_code == 0

    res = runner.invoke(cli, ["single-item"])
    assert res.exit_code == 0

    res = runner.invoke(cli, ["--all-items", "single-item"])
    assert res.exit_code == 2
    assert "Option 'all_items' conflicts with 'item'." in res.output
