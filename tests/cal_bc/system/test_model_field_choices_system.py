import pytest
from django.contrib.auth.models import User
from django.test import Client
from django.urls import reverse_lazy
from playwright.sync_api import Page, expect
from pytest_playwright.pytest_playwright import CreateContextCallback

from cal_bc.models.models.model import (
    FieldDisplayType,
    Model,
    Section,
    Subsection,
    Version,
)
from tests.channels_live_server_helper import ChannelsLiveServer


@pytest.mark.django_db(transaction=True)
class TestModelSystem:
    @pytest.fixture
    def user(self) -> User:
        return User.objects.create_superuser(username="caltrans")

    @pytest.fixture
    def session_id(self, client: Client, user: User) -> bytes:
        client.force_login(user)
        return client.cookies["sessionid"].value

    @pytest.fixture
    def session_cookie(self, channels_live_server: ChannelsLiveServer, session_id: bytes) -> dict:
        return {
            "name": "sessionid",
            "value": session_id,
            "secure": False,
            "url": channels_live_server.http_url,
        }

    @pytest.fixture
    def page(self, session_cookie: dict, new_context: CreateContextCallback) -> Page:
        page = new_context().new_page()
        page.context.add_cookies([session_cookie])
        return page


    @pytest.fixture
    def model(self) -> Model:
        return Model.objects.create(name="Cal-B/C Sketch", description="Best for early-stage highway or transit projects.", tags=["Transit", "Commuter Rail"])

    @pytest.fixture
    def version(self, model: Model) -> Version:
        return model.version_set.create(
            name="8.1",
            url="https://dot.ca.gov/-/media/dot-media/programs/transportation-planning/documents/new-state-planning/transportation-economics/cal-bc/2023-cal-bc/2023-non-federal-model/cal-bc-8-1-sketch-a11y.xlsm",
        )

    @pytest.fixture
    def section(self, version: Version) -> Section:
        return version.section_set.create(name="Project Information", code="1")

    @pytest.fixture
    def subsection_1A(self, section: Section) -> Subsection:
        return section.subsection_set.create(
            name="Project Data",
            code="A",
            description="This subsection contains the project data.",
            guide="All fields in this step are required."
        )

    @pytest.fixture(autouse=True)
    def group_1A_general_info(self, subsection_1A: Subsection) -> None:
        group = subsection_1A.group_set.create(
            name="General Information",
            description="This is the general information group.",
            position=1,
            guide="Enter the district, EA, and PPNO if available."
        )
        row_1 = group.row_set.create(
            position=1,
            guide="Enter a descriptive name for your project."
        )
        row_1.field_set.create(name="Project Name", cell="ProjName", display_type=FieldDisplayType.REQUIRED)

        row_2 = group.row_set.create(
            position=2,
            guide="Enter location data for your project."
        )
        field_state = row_2.field_set.create(name="State", cell="1) Project Information!E1")
        choice_group_state = field_state.choicegroup_set.create()
        choice_group_state.choice_set.create(
            name="Florida",
            value="Florida",
        )
        choice_group_state.choice_set.create(
            name="New Jersey",
            value="New Jersey",
        )
        field_district = row_2.field_set.create(name="District", cell="1) Project Information!E2")
        choice_group_district = field_district.choicegroup_set.create()
        choice_group_district.choice_set.create(
            name="District 1 - Jacksonville",
            value="District 1",
        )
        choice_group_district.choice_set.create(
            name="District 4 - Orlando",
            value="District 4",
        )

    def test_model_field_choices(self, page: Page, channels_live_server: ChannelsLiveServer) -> None:
        page.goto(f"{channels_live_server.http_url}{reverse_lazy('admin:index')}")
        page.wait_for_selector("text=Cal-B/C Admin")
        page.wait_for_selector("text=Site administration")

        page.locator(".app-models").get_by_role(
            "link", name="Groups", exact=True
        ).click()
        page.get_by_role(
            "link", name="General Information", exact=True
        ).click()

        state_is_selected_selector = "tbody tbody:has(:text('Florida')) td.field-is_selected input"
        expect(page.locator(state_is_selected_selector)).not_to_be_checked()
        page.locator(state_is_selected_selector).check()

        district_is_selected_selector = "tbody tbody:has(:text('Jacksonville')) td.field-is_selected input"
        expect(page.locator(district_is_selected_selector)).not_to_be_checked()
        page.locator(district_is_selected_selector).check()

        expect(page.locator(state_is_selected_selector)).to_be_checked()
        expect(page.locator(district_is_selected_selector)).to_be_checked()

        other_state_is_selected_selector = "tbody tbody:has(:text('New Jersey')) td.field-is_selected input"
        expect(page.locator(other_state_is_selected_selector)).not_to_be_checked()
        page.locator(other_state_is_selected_selector).check()

        expect(page.locator(other_state_is_selected_selector)).to_be_checked()
        expect(page.locator(state_is_selected_selector)).not_to_be_checked()
        expect(page.locator(district_is_selected_selector)).to_be_checked()

        page.get_by_role("button", name="Save and continue editing", exact=True).click()
        page.wait_for_selector(
            "text=he group “2 - General Information” was changed successfully. You may edit it again below."
        )

        page.close()
