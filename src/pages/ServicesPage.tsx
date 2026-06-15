import { useState } from "react";

import Container from "react-bootstrap/Container";

import Row from "react-bootstrap/Row";

import Col from "react-bootstrap/Col";

import Form from "react-bootstrap/Form";

import ServiceCard from "../components/ServiceCard";

import { services } from "../data/mockData";

function ServicesPage() {

    const [filter, setFilter] = useState("");

    const filteredServices =

        services.filter(service =>

            service.title

                .toLowerCase()

                .includes(filter.toLowerCase())

        );

    return (

        <Container className="mt-4">

            <Form.Control

                type="text"

                placeholder="Поиск по названию"

                value={filter}

                onChange={(e) =>

                    setFilter(e.target.value)

                }

            />

            <Row className="mt-4">

                {filteredServices.map(service => (

                    <Col

                        md={4}

                        className="mb-4"

                        key={service.id}

                    >

                        <ServiceCard

                            service={service}

                        />

                    </Col>

                ))}

            </Row>

        </Container>

    );

}

export default ServicesPage;